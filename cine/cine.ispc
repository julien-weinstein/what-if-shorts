// cine: photoreal ray-traced space + ground renderer (ISPC, one call = a band of rows).
// Everything is linear HDR; post (bloom, ACES, grain, captions) happens in cine.py.
typedef float<3> vec3;
#define PI 3.14159265f
struct Cam { float o[3], r[3], u[3], f[3]; float fov; };
struct Body { float c[3]; float r; float rot[9]; int type; float burn, cloud, night, melt, crack, atmo, spin, seed; };
struct Heat { float p[3]; float r, w, ring, ringw, temp; };
struct Vol { float c[3]; float a[3]; int kind; float r0, len, ang, thick, dens, temp, t, seed; };
struct Light { float p[3]; float col[3]; };
struct Scene {
  int W, H, spp, frame; Cam c0, c1; float sun[3]; float sunI; float sunDisc;
  int nb, nh, nv, nl; int sdf; float smk, disp; float starI, time;
  Body b[10]; Heat h[8]; Vol v[6]; Light l[4];
  // ground mode
  int ground; float hazeKm, seaAmp, tsuZ, tsuH, tsuW, cityH, cityLit, frontZ, frontH, frontT, cloudCov, terrAmp, skyGain, red;
  // black hole mode
  float bhOut, bhBright, bhTilt, bhSpin, bhRain, bhGlow; float ice;
};
struct Tex { int w, h; uniform int32 * uniform d; };
static uniform Tex TX[5];   // 0: day rgb + water, 1: night, cloud, topo, 0   2: moon rgb + bump   3: stars rgb
export void setTex(uniform int i, uniform int w, uniform int h, uniform int32 d[]) { TX[i].w = w; TX[i].h = h; TX[i].d = d; }

static inline float ex(float x) { return exp(clamp(x, -80.0f, 80.0f)); }
static inline float pw(float x, float y) { return x <= 1e-9f ? 0.0f : exp(clamp(y * log(max(x, 1e-9f)), -80.0f, 80.0f)); }
static inline float dot(vec3 a, vec3 b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
static inline float len(vec3 a) { return sqrt(dot(a, a)); }
static inline vec3 norm(vec3 a) { return a * rcp(max(1e-20f, len(a))); }
static inline vec3 cross(vec3 a, vec3 b) { vec3 r = { a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x }; return r; }
static inline vec3 V3(float x, float y, float z) { vec3 r = { x, y, z }; return r; }
static inline vec3 S3(float x) { vec3 r = { x, x, x }; return r; }
static inline vec3 L3(const uniform float a[3]) { vec3 r = { a[0], a[1], a[2] }; return r; }
static inline vec3 mix3(vec3 a, vec3 b, float t) { return a + (b - a) * t; }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline float sat(float x) { return clamp(x, 0.0f, 1.0f); }
static inline float ss(float a, float b, float x) { float t = sat((x - a) / (b - a)); return t*t*(3 - 2*t); }
static inline float sq(float x) { return x*x; }
static inline vec3 exp3(vec3 a) { return V3(ex(a.x), ex(a.y), ex(a.z)); }
static inline float fract(float x) { return x - floor(x); }

static inline unsigned int hsh(int x, int y, int z) {
  unsigned int h = (unsigned int)x * 0x8da6b343u + (unsigned int)y * 0xd8163841u + (unsigned int)z * 0xcb1ab31fu;
  h ^= h >> 15; h *= 0x2c1b3c6du; h ^= h >> 12; h *= 0x297a2d39u; h ^= h >> 15; return h;
}
static inline float h1(int x, int y, int z) { return (float)(int)(hsh(x, y, z) >> 8) * (1.0f / 16777216.0f); }
static float vn(vec3 p) {
  float fx = floor(p.x), fy = floor(p.y), fz = floor(p.z); int ix = (int)fx, iy = (int)fy, iz = (int)fz;
  float x = p.x - fx, y = p.y - fy, z = p.z - fz;
  x = x*x*x*(x*(x*6-15)+10); y = y*y*y*(y*(y*6-15)+10); z = z*z*z*(z*(z*6-15)+10);
  float a = mixf(mixf(h1(ix,iy,iz), h1(ix+1,iy,iz), x), mixf(h1(ix,iy+1,iz), h1(ix+1,iy+1,iz), x), y);
  float b = mixf(mixf(h1(ix,iy,iz+1), h1(ix+1,iy,iz+1), x), mixf(h1(ix,iy+1,iz+1), h1(ix+1,iy+1,iz+1), x), y);
  return mixf(a, b, z);
}
static inline vec3 rotn(vec3 p) { return V3(0.00f*p.x + 0.80f*p.y + 0.60f*p.z, -0.80f*p.x + 0.36f*p.y - 0.48f*p.z, -0.60f*p.x - 0.48f*p.y + 0.64f*p.z); }
static float fbm(vec3 p, uniform int oct) { float a = 0.5f, s = 0, n = 0; for (uniform int i = 0; i < oct; i++) { s += a * vn(p); n += a; a *= 0.5f; p = rotn(p) * 2.03f + 17.3f; } return s / n; }
static float ridge(vec3 p, uniform int oct) { float a = 0.5f, s = 0, n = 0; for (uniform int i = 0; i < oct; i++) { float v = 1 - abs(2*vn(p) - 1); s += a * v*v; n += a; a *= 0.5f; p = rotn(p) * 2.07f + 9.1f; } return s / n; }
static float vn2(float px, float pz) {
  float fx = floor(px), fz = floor(pz); int ix = (int)fx, iz = (int)fz; float x = px - fx, z = pz - fz; x = x*x*x*(x*(x*6-15)+10); z = z*z*z*(z*(z*6-15)+10);
  return mixf(mixf(h1(ix,7,iz), h1(ix+1,7,iz), x), mixf(h1(ix,7,iz+1), h1(ix+1,7,iz+1), x), z);
}

static inline float<4> texel(uniform int i, int x, int y) {
  uniform int w = TX[i].w, h = TX[i].h; x = x % w; x = x < 0 ? x + w : x; y = clamp(y, 0, h - 1);
  #pragma ignore warning(perf)
  int c = TX[i].d[y * w + x];
  float<4> r = { (float)(c & 255), (float)((c >> 8) & 255), (float)((c >> 16) & 255), (float)((c >> 24) & 255) }; return r * (1.0f/255.0f);
}
static float<4> tex(uniform int i, float u, float v) {
  float x = u * TX[i].w - 0.5f, y = v * TX[i].h - 0.5f; float fx = floor(x), fy = floor(y); int ix = (int)fx, iy = (int)fy; x -= fx; y -= fy;
  float<4> a = texel(i, ix, iy), b = texel(i, ix+1, iy), c = texel(i, ix, iy+1), d = texel(i, ix+1, iy+1);
  a = a + (b - a) * x; c = c + (d - c) * x; return a + (c - a) * y;
}
static inline float gx(float<4> a) { return a.x; }
static inline float gy(float<4> a) { return a.y; }
static inline float gz(float<4> a) { return a.z; }
static inline float gw(float<4> a) { return a.w; }
static inline void uvOf(vec3 n, float &u, float &v) { u = atan2(n.x, n.z) * (0.5f / PI) + 0.5f; v = acos(clamp(n.y, -1.0f, 1.0f)) / PI; }

// incandescence: T ~ 0.3 dull red .. 1 orange .. 2+ white-hot
static inline vec3 fireCol(float T) { T = max(T, 0.0f); float t2 = T*T; return V3(t2*1.6f, t2*T*0.52f, t2*t2*0.13f) * (1 + T); }

// ---- atmosphere (single scattering, Chapman light path). Units: planet radius = 1.
static inline float chap(float X, float mu) {
  float c = sqrt(X * (PI/2)); float am = abs(mu); float up = c / ((c - 1) * am + 1);
  if (mu >= 0) return up; float x0 = sqrt(max(0.0f, 1 - mu*mu)) * X; float c0 = sqrt(max(0.0f, x0) * (PI/2)); return min(1e6f, 2 * c0 * ex(min(60.0f, X - x0)) - up);
}
struct Atm { vec3 L, T; };
static Atm atmos(vec3 ro, vec3 rd, float t0, float t1, vec3 sun, uniform float H, uniform float hm, const uniform float tau[3], uniform float mie, uniform int N, uniform bool nearDense) { 
  Atm r; r.L = S3(0); vec3 od = S3(0); float mu = dot(rd, sun); vec3 tR = L3(tau);
  float pR = 0.0597f * (1 + mu*mu), g = 0.78f, pM = 0.0796f * (1 - g*g) / pw(max(0.001f, 1 + g*g - 2*g*mu), 1.5f);
  float prev = 0;
  for (uniform int i = 0; i < N; i++) {
    float a = (float)(i + 1) / N; float s = nearDense ? a*a*a : a; float mid = 0.5f * (s + prev), ds = (s - prev) * (t1 - t0); prev = s;
    vec3 p = ro + rd * (t0 + mid * (t1 - t0)); float R = len(p), h = max(0.0f, R - 1); float m = dot(p, sun) / R;
    float dR = ex(-h / H) / H, dM = ex(-h / hm) / hm;
    vec3 dO = tR * (dR * ds) + S3(mie * dM * ds);
    float cR = ex(-h / H) * chap(R / H, m), cM = ex(-h / hm) * chap(R / hm, m);
    vec3 at = exp3(S3(0) - (od + dO * 0.5f + tR * cR + S3(mie * 1.1f * cM)));
    r.L = r.L + at * (tR * (dR * ds * pR) + S3(mie * dM * ds * pM)); od = od + dO;
  }
  // cheap multiple scattering lift
  r.T = exp3(S3(0) - od); return r;
}
static inline bool isect(vec3 ro, vec3 rd, float R, float &t0, float &t1) { float b = dot(ro, rd); vec3 q = ro - rd * b; float d = R*R - dot(q, q); if (d < 0) return false; d = sqrt(d); t0 = -b - d; t1 = -b + d; return t1 > 0; }

static vec3 stars(vec3 rd, float I) {
  float u, v; uvOf(V3(rd.x, 0.86f*rd.y + 0.5f*rd.z, -0.5f*rd.y + 0.86f*rd.z), u, v); float<4> t = tex(3, u, v);
  vec3 c = V3(sq(t.x), sq(t.y), sq(t.z)) * 0.5f;
  vec3 col = c; // crisp procedural stars
  for (uniform int k = 0; k < 2; k++) { uniform float f = k == 0 ? 90.0f : 200.0f; vec3 p = rd * f; int ix = (int)floor(p.x), iy = (int)floor(p.y), iz = (int)floor(p.z); float h = h1(ix, iy, iz + k*77);
    if (h > 0.9915f) { vec3 q = norm(V3(ix + 0.2f + 0.6f*h1(iy,ix,iz), iy + 0.2f + 0.6f*h1(iz,iy,ix), iz + 0.2f + 0.6f*h1(ix,iz,iy))); float d = len(rd - q) * 900; float m = pw(h1(ix+5, iy, iz), 6.0f) * 6 + 0.12f; col = col + mix3(V3(1.0f,0.8f,0.62f), V3(0.7f,0.85f,1.25f), h1(ix,iy+9,iz)) * (m * ex(-d*d*1.3f)); } }
  return col * I;
}

// ---- heat field from impacts (world space)
static float heatAt(uniform Scene * uniform S, vec3 p, float &ring) {
  float h = 0; ring = 0;
  for (uniform int i = 0; i < S->nh; i++) { uniform Heat * uniform q = &S->h[i]; float d = len(p - L3(q->p)); h = max(h, q->temp * (1 - ss(q->r - q->w, q->r + q->w, d))); if (q->ring > 0) ring += ex(-sq((d - q->ring) / q->ringw)); }
  return h;
}
static vec3 lava(vec3 n, float h, float f, float t, uniform float seed) {   // h 0..~1.6
  vec3 q = n * f + seed; vec3 w = V3(fbm(q + 3.1f, 3), fbm(q + 7.7f, 3), fbm(q + 1.3f, 3)) - 0.5f; float r = ridge(q + w * 1.6f + V3(0, t, 0), 5), b = fbm(q * 0.6f + w, 4);
  float T = h * (0.45f + 0.75f * b) + (r - 0.42f) * 1.5f * sat(h * 1.6f); T = T * ss(0.02f, 0.45f, h); return fireCol(max(0.0f, T) * 1.05f);
}

// ---- the other planets: spacecraft maps (tex 4, 1024 rows each) with procedural fine detail
static inline float<4> ptex(uniform int k, float u, float v) { return tex(4, u, (k * 1024.0f + 2 + sat(v) * 1020.0f) / TX[4].h); }
static inline vec3 toL(uniform Body * uniform B, vec3 w) { uniform float * uniform R = B->rot; return V3(R[0]*w.x + R[1]*w.y + R[2]*w.z, R[3]*w.x + R[4]*w.y + R[5]*w.z, R[6]*w.x + R[7]*w.y + R[8]*w.z); }
static inline vec3 toW(uniform Body * uniform B, vec3 l) { uniform float * uniform R = B->rot; return V3(R[0]*l.x + R[3]*l.y + R[6]*l.z, R[1]*l.x + R[4]*l.y + R[7]*l.z, R[2]*l.x + R[5]*l.y + R[8]*l.z); }
// Saturn's rings: 1.24 to 2.27 planet radii in the equator plane
static inline vec3 ringTex(float r, float &al) { float x = (r - 1.24f) / 1.03f; if (x < 0 || x > 1) { al = 0; return S3(0); } float<4> t = tex(4, 0.002f + 0.996f * x, (5128.0f) / TX[4].h); float f = 0.82f + 0.36f * vn2(r * 260, 1) * vn2(r * 90, 5) * 1.6f; al = sat(t.w * 1.15f) * ss(0.0f, 0.02f, x) * ss(1.0f, 0.99f, x); return V3(t.x*t.x, t.y*t.y, t.z*t.z) * V3(2.1f, 1.95f, 1.75f) * f; }
static vec3 rings(uniform Scene * uniform S, uniform Body * uniform B, vec3 ro, vec3 rd, vec3 sun, float tb, float &al, float &t) {
  al = 0; vec3 o = toL(B, ro - L3(B->c)) / B->r, d = toL(B, rd), s = toL(B, sun); t = abs(d.y) < 1e-6f ? -1 : -o.y / d.y * B->r; if (t <= 0 || t > tb) return S3(0);
  vec3 q = o + d * (t / B->r); vec3 c = ringTex(sqrt(q.x*q.x + q.z*q.z), al); float b = dot(q, s); float sh = b < 0 ? ss(0.96f, 1.03f, len(q - s * b)) : 1.0f; float lit = s.y * o.y > 0 ? 1.0f : 0.35f; al *= 1 - B->burn; return c * (S->sunI * (0.03f + sh * lit * (0.35f + 0.65f * sqrt(abs(s.y))))); }

static vec3 bodyShade(uniform Scene * uniform S, uniform Body * uniform B, vec3 p, vec3 nG, vec3 rd, vec3 sun) {
  vec3 nw = norm(p - L3(B->c)); uniform float * uniform R = B->rot;
  vec3 n = V3(R[0]*nw.x + R[1]*nw.y + R[2]*nw.z, R[3]*nw.x + R[4]*nw.y + R[5]*nw.z, R[6]*nw.x + R[7]*nw.y + R[8]*nw.z);
  float ring; float h = heatAt(S, p, ring); float edge = fbm(n * 9 + B->seed, 4); h = h * (0.55f + 0.9f * edge); h = max(h, B->melt * (0.6f + 0.8f * edge));
  float ndl = dot(nG, sun), dl = sat(ndl); vec3 V = S3(0) - rd; vec3 col, emi = S3(0); vec3 sunC = V3(1.0f, 0.96f, 0.9f) * S->sunI;
  float u, v; uvOf(n, u, v); vec3 alb;
  if (B->type == 0) {   // Earth
    float<4> d = tex(0, u, v), e = tex(1, u, v); alb = V3(d.x*d.x, d.y*d.y, d.z*d.z); float w = d.w;
    vec3 east = norm(V3(n.z, 0, -n.x)), north = cross(n, east); uniform float eps = 1.0f / 2048; float hx = gz(tex(1, u + eps, v)) - e.z, hy = gz(tex(1, u, v - eps*2)) - e.z;
    float det = fbm(n * 260, 3) - 0.5f;
    vec3 nl = norm(n - east * (hx * 7) * (1-w) - north * (hy * 7) * (1-w) + (east + north) * (det * 0.12f * (1-w)));
    vec3 bn = V3(R[0]*nl.x + R[3]*nl.y + R[6]*nl.z, R[1]*nl.x + R[4]*nl.y + R[7]*nl.z, R[2]*nl.x + R[5]*nl.y + R[8]*nl.z); bn = norm(bn + (nG - nw));
    alb = alb * (1 + det * 0.35f * (1 - w)); alb = mix3(alb * V3(1.25f,1.12f,0.95f), V3(0.004f, 0.018f, 0.050f) + alb * 0.45f, w);
    float cu = u + B->spin; float<4> c0 = tex(1, cu, v); float cd = fbm(n * 70 + 5, 4); float cl = B->cloud * ss(0.10f, 0.75f, c0.y + (cd - 0.5f) * 0.45f * ss(0.02f, 0.3f, c0.y));
    // cloud shading: sample toward the sun
    vec3 sl = V3(R[0]*sun.x + R[1]*sun.y + R[2]*sun.z, R[3]*sun.x + R[4]*sun.y + R[5]*sun.z, R[6]*sun.x + R[7]*sun.y + R[8]*sun.z); float su, sv; uvOf(norm(n + sl * 0.006f), su, sv);
    float cs = gy(tex(1, su + B->spin, sv)); float shade = 1 - 0.75f * sat(cs * B->cloud) * (1 - cl); float cb = clamp(1 + (c0.y - cs) * 1.1f, 0.55f, 1.25f);
    // scorch
    float bu = B->burn; float bn1 = fbm(n * 14 + 2, 4); vec3 ash = mix3(V3(0.05f,0.036f,0.03f), V3(0.16f,0.10f,0.07f), bn1); alb = mix3(alb, ash, bu);
    float dW = sat(dot(bn, sun)) * ss(-0.08f, 0.12f, ndl); col = alb * sunC * (dW * shade);
    vec3 hv = norm(sun + V); float nh = sat(dot(bn + (nG-nw)*0.0f, hv)); float fr = 0.02f + 0.98f * pw(1 - sat(dot(nG, V)), 5.0f);
    col = col + sunC * (w * (1 - bu) * shade * dl * (pw(nh, 260.0f) * 0.7f + pw(nh, 28.0f) * 0.035f) * (0.35f + fr)) ;
    vec3 ccol = mix3(V3(0.92f,0.94f,0.97f), V3(0.17f,0.12f,0.10f), bu * 0.9f); col = mix3(col, ccol * sunC * (ss(-0.10f, 0.7f, ndl) * cb * 0.85f), cl * (0.92f));
    float nt = 1 - ss(-0.16f, 0.06f, ndl); float li = pw(e.x, 1.6f) * (0.6f + 0.9f * vn(n * 900)); emi = V3(1.0f, 0.62f, 0.26f) * (li * nt * B->night * 3.2f * (1 - 0.8f * cl) * (1 - bu));
    if (bu > 0) { float fz = ridge(n * 40 + 4, 4) * (1 - w); emi = emi + fireCol(ss(0.52f, 0.95f, fz * (0.6f + 0.8f*bn1)) * bu * 1.1f) * (1 - 0.6f*cl); }
    if (ring > 0) { col = col + V3(1.0f, 0.85f, 0.7f) * (ring * (0.12f + dl) * ss(0.30f, 0.75f, fbm(n * 26 + B->seed, 5)) * 0.75f); emi = emi + fireCol(0.62f) * ring * edge; }
  } else if (B->type == 1) {  // Moon
    float<4> d = tex(2, u, v); vec3 east = norm(V3(n.z, 0, -n.x)), north = cross(n, east); uniform float eps = 1.0f / TX[2].w; float hx = gx(tex(2, u + eps*1.5f, v)) - gx(tex(2, u - eps*1.5f, v)), hy = gx(tex(2, u, v - eps*3)) - gx(tex(2, u, v + eps*3));
    vec3 nl = norm(n - (east * hx + north * hy) * 1.5f); vec3 bn = V3(R[0]*nl.x + R[3]*nl.y + R[6]*nl.z, R[1]*nl.x + R[4]*nl.y + R[7]*nl.z, R[2]*nl.x + R[5]*nl.y + R[8]*nl.z); bn = norm(bn + (nG - nw));
    alb = V3(d.x*d.x, d.y*d.y, d.z*d.z) * 0.62f; col = alb * sunC * sat(dot(bn, sun)) ;
    if (B->crack > 0) { vec3 q = n * 3.2f + 4; vec3 w = V3(fbm(q+3,3), fbm(q+9,3), fbm(q+1,3)) - 0.5f; float r = ridge(q + w * 1.2f, 4); emi = fireCol(ss(1.0f - 0.45f*B->crack, 1.02f, r) * 1.5f * B->crack); }
    if (ring > 0) emi = emi + fireCol(0.8f) * ring;
  } else if (B->type == 2) {  // Neptune
    vec3 q = n * 3; vec3 w = V3(fbm(q + 5, 4), 0, fbm(q + 11, 4)) - 0.5f; float lat = n.y + w.x * 0.05f; float band = fbm(V3(1.7f, lat * 9 + w.z * 0.5f, 0.3f), 4); float str = fbm(V3(n.x * 5 + w.x, n.y * 34 + w.z*3, n.z * 5) + S->time * 0.05f, 5);
    alb = mix3(V3(0.008f, 0.040f, 0.24f), V3(0.035f, 0.17f, 0.52f), sat(band * 1.25f - 0.15f)); alb = alb * (0.72f + 0.62f * str);
    vec3 sc = norm(V3(0.35f, -0.36f, 0.86f)); vec3 dq = n - sc; float sd = sqrt(sq(dq.x * 0.75f) + sq(dq.y * 1.75f) + sq(dq.z*0.6f)) + (str - 0.5f) * 0.05f; alb = alb * mixf(0.42f, 1.0f, ss(0.12f, 0.24f, sd));
    float dt2 = fbm(V3(n.x * 26, n.y * 90, n.z * 26) + w * 5, 5), blt = ss(-0.25f, 0.25f, sin(lat * 13 + w.x * 1.6f)); alb = alb * V3(0.42f, 0.36f, 0.46f) * ((0.45f + 0.75f * blt) * (0.35f + 1.3f * dt2)); float ci = ss(0.62f, 0.95f, fbm(V3(n.x * 5 + w.x*4, n.y * 26 + w.z * 4, n.z * 5) + 3, 6)) * ss(0.45f, 0.62f, fbm(n * 2.2f + 8, 3)) * (ss(0.05f,0.35f,abs(n.y + 0.12f))) ; float rim = ex(-sq((sd - 0.25f) / 0.03f)) * ss(0.4f, 0.65f, str); alb = mix3(alb, V3(0.85f,0.92f,1.0f), sat(ci * 0.8f + rim * 0.35f));
    float wr = pw(sat(dot(nG, V)), 0.35f); col = alb * sunC * (ss(-0.05f, 1.0f, ndl) * wr * 1.15f); if (ring > 0) { col = col + V3(0.7f,0.85f,1.1f) * (ring * (0.1f + dl) * ss(0.30f, 0.72f, fbm(n * 14 + w * 2, 5)) * 1.1f); }
    if (B->burn > 0) emi = fireCol(B->burn * ss(0.35f, 0.8f, str)) ;
  } else if (B->type == 3) {  // Titan-like haze world
    float b = fbm(V3(n.x*2, n.y*7, n.z*2), 4); alb = V3(0.62f,0.36f,0.10f) * (0.8f + 0.4f*b); col = alb * sunC * ss(-0.12f, 1.0f, ndl);
  } else if (B->type >= 5 && B->type <= 9) {   // 5 Jupiter 6 Saturn 7 Mars 8 Mercury 9 Uranus
    uniform bool gas = B->type != 7 && B->type != 8; uniform int k = B->type - 5;
    if (gas) { vec3 q = V3(n.x * 5, n.y * 30, n.z * 5); vec3 w = V3(fbm(q + 5 + S->time * 0.02f, 4), fbm(q * 1.7f + 11, 4), fbm(V3(n.x * 16, n.y * 60, n.z * 16) + 2, 4)) - 0.5f; uniform float am = B->type == 5 ? 1.0f : 0.45f;
      float<4> d = ptex(k, u + (w.x * 0.012f + w.z * 0.005f) * am, v + (w.y * 0.009f + w.z * 0.003f) * am); float fn = fbm(V3(n.x * 22 + w.x * 14, n.y * 170 + w.y * 16, n.z * 22 + w.z * 14), 5) - 0.5f; float sw = ridge(V3(n.x * 14 + w.y * 9, n.y * 55 + w.x * 9, n.z * 14), 4) - 0.45f; alb = V3(d.x*d.x, d.y*d.y, d.z*d.z) * (1 + (fn * 0.75f + sw * 0.35f) * am); if (B->type == 5) alb = V3(pw(alb.x, 1.35f), pw(alb.y, 1.35f), pw(alb.z, 1.35f)) * V3(0.72f, 0.58f, 0.46f); if (B->type == 6) alb = V3(pw(alb.x, 1.5f), pw(alb.y, 1.5f), pw(alb.z, 1.5f)) * V3(0.58f, 0.50f, 0.42f);  if (B->type == 9) alb = alb * V3(0.42f, 0.52f, 0.60f);
      float sh = 1; if (B->type == 6 && ndl > 0) { vec3 s = toL(B, sun); float t = -n.y / (abs(s.y) < 0.02f ? 0.02f : s.y); if (t > 0) { vec3 z = n + s * t; float a; ringTex(sqrt(z.x*z.x + z.z*z.z), a); sh = 1 - a * 0.8f * (1 - B->burn); } }
      col = alb * sunC * (ss(-0.04f, 1.0f, ndl) * pw(sat(dot(nG, V)), 0.35f) * 1.15f * sh); if (ring > 0) col = col + V3(0.35f, 0.26f, 0.20f) * (ring * (0.15f + dl) * ss(0.3f, 0.72f, fbm(n * 14 + w * 2, 5)) * S->sunI);
      if (B->burn > 0) emi = fireCol(B->burn * ss(0.30f, 0.8f, fbm(V3(n.x * 6, n.y * 16, n.z * 6) + w * 3, 5))); }
    else { float<4> d = ptex(k, u, v); uniform float eps = 1.0f / 1024; vec3 east = norm(V3(n.z, 0, -n.x)), north = cross(n, east); uniform float bs = B->type == 7 ? 1.2f : 2.2f; float hx = (gw(ptex(k, u + eps, v)) - gw(ptex(k, u - eps, v))) * bs, hy = (gw(ptex(k, u, v - eps*2)) - gw(ptex(k, u, v + eps*2))) * bs;
      vec3 p1 = n * (B->type == 7 ? 34.0f : 22.0f); float e2 = 0.04f; float f0 = ridge(p1, 5), fx = ridge(p1 + east * e2, 5) - f0, fy = ridge(p1 + north * e2, 5) - f0; if (B->type == 8) { float<4> a = tex(2, u * 1.0f + 0.37f, v), b = tex(2, u + 0.37f + 1.0f / 4096, v), c = tex(2, u + 0.37f, v - 1.0f / 2048); hx += (gx(b) - gx(a)) * 1.6f; hy += (gx(c) - gx(a)) * 1.6f; }
      vec3 nl = norm(n - (east * hx + north * hy) - (east * fx + north * fy) * (B->type == 7 ? 1.7f : 1.1f)); vec3 bn = norm(toW(B, nl) + (nG - nw)); alb = V3(d.x*d.x, d.y*d.y, d.z*d.z) * (0.75f + 0.5f * fbm(n * 60, 5)) * (B->type == 7 ? 1.05f : 0.8f); if (B->type == 7) alb = alb * V3(1.05f, 1.0f, 0.95f);
      col = alb * sunC * (sat(dot(bn, sun)) * ss(-0.03f, 0.08f, ndl)); if (B->burn > 0) { col = col * (1 - 0.6f * B->burn); emi = fireCol(ss(0.5f, 0.95f, ridge(n * 14 + 4, 5) * (0.6f + 0.8f * fbm(n * 5, 4))) * B->burn * 1.3f); } if (ring > 0) emi = emi + fireCol(0.7f) * ring * edge; }
  } else if (B->type == 10) {   // Venus: thick sulphuric cloud with the Y-shaped flow
    float la = abs(n.y); vec3 q = V3(n.x * 2.0f, n.y * 5 + la * 2.2f, n.z * 2.0f); vec3 w = V3(fbm(q + 3, 4), fbm(q + 8, 4), fbm(q + 1, 4)) - 0.5f; float f = fbm(V3((n.x + n.z * la) * 3, n.y * 11, (n.z - n.x * la) * 3) + w * 2.6f, 6); alb = mix3(V3(0.20f, 0.105f, 0.034f), V3(0.52f, 0.38f, 0.19f), ss(0.22f, 0.72f, f)); col = alb * sunC * (ss(-0.10f, 1.0f, ndl) * 0.8f); if (ring > 0) col = col + alb * (ring * (0.1f + dl) * 2.0f); if (B->burn > 0) emi = fireCol(B->burn * ss(0.3f, 0.8f, f));
  } else if (B->type == 11) {   // red supergiant: a few continent-sized boiling cells, fine granulation, dark limb
    float tm = S->time * 0.05f; vec3 q = n * 2.1f + B->seed; vec3 w = V3(fbm(q + V3(3.1f, tm, 0), 4), fbm(q + V3(7.7f, 0, tm), 4), fbm(q + V3(1.3f, tm, tm), 4)) - 0.5f; float big = fbm(q + w * 1.9f, 5), ce = 1 - ridge(n * 5.0f + w * 3.0f + B->seed + tm, 5), gr = 1 - ridge(n * 26 + w * 8 + tm * 2, 4), fi = fbm(n * 90 + w * 20, 4); float mu = sat(dot(nG, V));
    float T = 0.30f + 1.05f * ss(0.30f, 0.72f, big) + 0.55f * (ce - 0.5f) + 0.30f * (gr - 0.5f) + 0.22f * (fi - 0.5f); T = T * (0.42f + 0.62f * pw(mu, 0.55f)); col = S3(0); emi = fireCol(max(0.10f, T) * 0.80f) * V3(1.05f, 0.80f, 0.55f);
  } else { col = S3(0); float g = fbm(n * 12 + S->time * 0.3f, 5); emi = fireCol(1.2f + g); }
  for (uniform int i = 0; i < S->nl; i++) { vec3 d = L3(S->l[i].p) - p; float d2 = dot(d, d); col = col + (B->type == 2 ? alb : alb + 0.02f) * L3(S->l[i].col) * (sat(dot(nG, d * rsqrt(d2)) * 0.8f + 0.2f) / (d2 + 0.02f)); }
  if (h > 0.01f) { vec3 la = lava(n, h, 11.0f, S->time * 0.02f, B->seed); float k = ss(0.05f, 0.4f, h); col = mix3(col, col * 0.15f + V3(0.02f,0.012f,0.01f) * dl, k); emi = emi * (1 - k) + la; }
  return col + emi;
}

// ---- volumes: impact ejecta sheet / fireball / debris cloud
static inline float volDens(uniform Vol * uniform q, vec3 p, float &T) {
  vec3 d = p - L3(q->c), a = L3(q->a); float z = dot(d, a); vec3 rv = d - a * z; float rho = len(rv); T = 0;
  if (q->kind == 0) {   // conical sheet: launched from ring r0 at angle ang (0 = in contact plane, pi/2 = along axis), reach len
    float az = q->ang < 0 ? abs(z) : z; uniform float an = abs(q->ang); uniform float ca = cos(an), sa = sin(an);
    float s = (rho - q->r0) * ca + az * sa, e = -(rho - q->r0) * sa + az * ca; if (s < -q->thick * 2 || s > q->len) return 0; vec3 d0 = norm(rv); float stk = fbm(d0 * 5 + q->seed, 4); float sn = s / (q->len * (0.42f + 0.95f * stk)); if (sn > 1) return 0;
    float wd = q->thick * (0.35f + 1.3f * sat(sn)); vec3 dir = norm(rv); vec3 np = V3(dir.x * 9, dir.y * 9, dir.z * 9) + a * (e / wd * 0.7f) + dir * (sn * 3.0f - q->t * 0.6f) + q->seed;
    float n = fbm(np, 5); float clump = fbm(d * (3.5f / q->len) * 2 + q->seed * 2, 4); float g = ex(-sq(e / wd + (n - 0.5f) * 1.6f)); float fade = (1 - ss(0.25f + 0.9f * (n - 0.15f), 1.0f, sn)) * ss(-2.0f, 0.0f, s / q->thick) * (1 - ss(0.62f, 1.0f, s / q->len));   // fades out before the reach limit: no straight cut edge
    float D = g * fade * ss(0.44f, 0.70f, n * 0.62f + clump * 0.45f) * q->dens; T = q->temp * (1.1f - 0.9f * sat(sn)) * (0.30f + 1.15f * ss(0.25f, 0.75f, n)); return D;
  }
  float R = len(d); if (R > q->len) return 0;
  if (q->kind == 1) {   // fireball
    vec3 dir = d / max(R, 1e-6f); float n = fbm(d * (4.0f / q->len) + dir * 0.8f - dir * (q->t * 0.8f) + q->seed, 5); float x = R / q->len; float D = ss(0.0f, 0.28f, (1 - x) - (1 - n) * 0.75f + 0.12f) * q->dens; T = q->temp * (1.3f - 0.9f * x) * (0.4f + 1.1f * n); return D;
  }
  // debris disc (r0 inner radius, len outer, thick half height)
  float n = fbm(V3(rho * 9 / q->len * 3, atan2(dot(rv, V3(a.y, a.z, a.x)), rho) * 1.5f, z * 3) + q->seed, 4) * 0.6f + 0.4f * fbm(d * 9 + q->seed, 3);
  float D = ex(-sq(z / (q->thick * (0.4f + rho)))) * ss(q->r0, q->r0 * 1.15f, rho) * (1 - ss(q->len * 0.55f, q->len, rho)) * ss(0.35f, 0.75f, n) * q->dens; T = q->temp * (1.2f - rho / q->len) * (0.5f + n); return D;
}
static inline bool volBound(uniform Vol * uniform q, vec3 ro, vec3 rd, float &a, float &b) { uniform float R = q->kind == 0 ? q->len + q->r0 + q->thick : q->len; return isect(ro - L3(q->c), rd, R, a, b); }
static void volumes(uniform Scene * uniform S, vec3 ro, vec3 rd, float tmax, float jit, vec3 sun, vec3 &L, float &Tr) {
  L = S3(0); Tr = 1;
  for (uniform int i = 0; i < S->nv; i++) { uniform Vol * uniform q = &S->v[i]; float a, b; if (q->dens <= 0) continue;
    if (volBound(q, ro, rd, a, b)) { a = max(a, 0.0f); b = min(b, tmax); if (b > a) { uniform int N = 56; float ds = (b - a) / N;
      float t = a + jit * ds;
      for (uniform int k = 0; k < N; k++) { if (Tr > 0.01f) { float T; float D = volDens(q, ro + rd * t, T); if (D > 0.001f) { float al = 1 - ex(-D * ds); vec3 sm = V3(0.10f,0.075f,0.065f) * (S->sunI * 0.25f); L = L + (fireCol(T) * 0.9f + sm) * (al * Tr); Tr *= 1 - al * 0.92f; } } t += ds; } } } }
}

// ---- merged-planet SDF
static float mapS(uniform Scene * uniform S, vec3 p) {
  float d = len(p - L3(S->b[0].c)) - S->b[0].r;
  for (uniform int i = 1; i < S->nb; i++) { if (S->b[i].type >= 90) continue; float e = len(p - L3(S->b[i].c)) - S->b[i].r; uniform float k = S->smk; float h = sat(0.5f + 0.5f * (e - d) / k); d = mixf(e, d, h) - k * h * (1 - h); }
  float r; float h = heatAt(S, p, r); if (S->disp > 0) d -= S->disp * (h * (fbm(p * 5 + 3, 5) - 0.42f) * 1.6f + r * 0.35f); return d;
}

static vec3 traceSpace(uniform Scene * uniform S, vec3 ro, vec3 rd, float jit, float &depth) {
  vec3 sun = L3(S->sun); vec3 col = S3(0); float tb = 1e9f; int id = -1; vec3 nG = S3(0);
  if (S->sdf) { float t = 1e9f, te = 0; for (uniform int i = 0; i < S->nb; i++) { float a, b; if (isect(ro - L3(S->b[i].c), rd, S->b[i].r * 1.12f + S->disp * 1.5f + S->smk * 0.35f, a, b)) { t = min(t, max(a, 0.0f)); te = max(te, b); } }
    if (te > 0) { bool hit = false; for (uniform int k = 0; k < 110; k++) { if (!hit && t < te) { float d = mapS(S, ro + rd * t); if (d < 0.0006f * max(1.0f, t)) hit = true; else t += d * 0.75f; } }
      if (hit) { tb = t; vec3 p = ro + rd * t; uniform float e = 0.0025f; float d0 = mapS(S, p); nG = norm(V3(mapS(S, p + V3(e,0,0)) - d0, mapS(S, p + V3(0,e,0)) - d0, mapS(S, p + V3(0,0,e)) - d0)); float best = 1e9f; for (uniform int i = 0; i < S->nb; i++) { float d = len(p - L3(S->b[i].c)) - S->b[i].r; if (d < best) { best = d; id = i; } } } }
  } else for (uniform int i = 0; i < S->nb; i++) { float a, b; if (isect(ro - L3(S->b[i].c), rd, S->b[i].r, a, b) && a > 0 && a < tb) { tb = a; id = i; } }
  if (id >= 0) { vec3 p = ro + rd * tb; for (uniform int i = 0; i < S->nb; i++) if (id == i) { if (!S->sdf) nG = norm(p - L3(S->b[i].c));
      float sh = 1; for (uniform int j = 0; j < S->nb; j++) if (j != i) { vec3 q = p - L3(S->b[j].c); float b = dot(q, sun); if (b < 0) { float dd = len(q - sun * b) / S->b[j].r; sh = min(sh, ss(0.93f, 1.05f, dd)); } }
      vec3 on = bodyShade(S, &S->b[i], p, nG, rd, sun); if (sh < 0.999f) { vec3 dark = bodyShade(S, &S->b[i], p, nG, rd, S3(0) - nG); on = mix3(dark * 0.9f, on, sh); } col = on; } }
  else { col = stars(rd, S->starI); float m = dot(rd, sun); if (S->sunDisc > 0 && m > 0) { float an = acos(min(1.0f, m)); col = col + V3(1.0f,0.95f,0.86f) * (S->sunDisc * (60 * ss(0.012f, 0.009f, an) + 0.5f * ex(-an * 26) + 0.05f * ex(-an * 6))); } }
  // atmospheres
  for (uniform int i = 0; i < S->nb; i++) { uniform Body * uniform B = &S->b[i]; if (B->atmo <= 0) continue; float a, b; vec3 o = (ro - L3(B->c)) / B->r; uniform float H = B->type == 2 || B->type == 9 ? 0.007f : (B->type == 3 || B->type == 10 ? 0.012f : (B->type == 5 || B->type == 6 ? 0.004f : 0.0042f)); uniform float top = 1 + H * 7;
    if (isect(o, rd, top, a, b)) { a = max(a, 0.0f); b = min(b, tb / B->r); if (b > a) { uniform float tau[3]; if (B->type == 2) { tau[0]=0.03f; tau[1]=0.09f; tau[2]=0.24f; } else if (B->type == 3) { tau[0]=0.5f; tau[1]=0.3f; tau[2]=0.12f; } else if (B->type == 10) { tau[0]=0.30f; tau[1]=0.22f; tau[2]=0.11f; } else if (B->type == 5 || B->type == 6) { tau[0]=0.10f; tau[1]=0.08f; tau[2]=0.05f; } else if (B->type == 7) { tau[0]=0.030f; tau[1]=0.018f; tau[2]=0.012f; } else if (B->type == 9) { tau[0]=0.04f; tau[1]=0.12f; tau[2]=0.16f; } else { tau[0]=0.055f*B->atmo; tau[1]=0.13f*B->atmo; tau[2]=0.30f*B->atmo; }
        Atm A = atmos(o, rd, a, b, sun, H, H * 0.35f, tau, 0.02f, 12, false); vec3 tint = mix3(S3(1), V3(1.6f, 0.6f, 0.25f), B->burn * 0.8f); col = col * A.T + A.L * tint * (S->sunI * 2.7f);
        float ring; if (S->nh > 0) { vec3 pm = ro + rd * (0.5f * (a + b) * B->r); float hh = heatAt(S, pm, ring); col = col + fireCol(0.75f) * ((1 - A.T.z) * hh * 0.9f); } } } }
  if (!S->sdf) for (uniform int i = 0; i < S->nb; i++) if (S->b[i].type == 6) { float al, t; vec3 c = rings(S, &S->b[i], ro, rd, sun, tb, al, t); col = mix3(col, c, al); if (al > 0.6f) tb = t; }
  vec3 L; float Tr; volumes(S, ro, rd, tb, jit, sun, L, Tr); col = col * Tr + L; depth = Tr > 0.35f ? tb : min(tb, 1e8f); return col;
}

// ================================================================ black hole: Schwarzschild geodesics, rs = 1
static vec3 discCol(uniform Scene * uniform S, vec3 p, vec3 v, float &al, float gs) {
  float r = len(p); al = 0; uniform float ri = 3.0f, ro = S->bhOut; if (r < ri || r > ro) return S3(0);
  float w = 0.7071f / (r * sqrt(r)); float t = S->time * S->bhSpin; vec3 res = S3(0); float dens = 0;
  // two overlapping advected phases avoid winding the pattern up forever
  for (uniform int k = 0; k < 2; k++) { uniform float ph = S->time * 0.12f + 0.5f * k; uniform float fr = ph - floor(ph); uniform float wt = 1 - abs(2 * fr - 1); float a = atan2(p.z, p.x) + w * S->bhSpin * 18 * (fr - 0.5f) + 40 * w; 
    vec3 q = V3(cos(a) * r * 0.35f, r * 2.3f, sin(a) * r * 0.35f) + 13.7f * (k + 1) + floor(ph) * 5.0f; float n = fbm(q, 5) * 0.65f + 0.35f * fbm(V3(cos(a) * r, r * 7, sin(a) * r) * 0.9f, 3); dens += wt * ss(0.25f, 0.8f, n); }
  float x = ri / r; float T = pw(x, 0.75f) * pw(max(0.0f, 1 - sqrt(x * 0.985f)), 0.25f) * 2.05f;
  vec3 orb = norm(V3(-p.z, 0, p.x)); float beta = sqrt(0.5f / max(0.6f, r - 1)); float g = sqrt(max(0.02f, 1 - 1.5f / r)) / (1 + beta * dot(orb, v) * 0.85f) * min(gs, 2.6f);
  float Tg = T * pw(g, 0.9f); vec3 c = fireCol(Tg * 1.28f + 0.12f) * pw(g, 1.4f); float ed = ss(ri, ri * 1.08f, r) * (1 - ss(ro * 0.45f, ro, r)); al = sat(ed * (0.25f + dens * 1.0f)) ; return c * ((0.28f + 1.5f * dens) * S->bhBright * ed);
}
// bhRain = 1: the camera is falling freely from far away. In Painleve-Gullstrand coordinates the backward ray that arrives from view direction d
// starts with coordinate velocity d + beta*er (beta = 1/sqrt(r)) and energy at infinity E = 1 + beta*(d.er) in units of the seen energy. Valid outside AND inside the horizon.
static vec3 traceBH(uniform Scene * uniform S, vec3 ro, vec3 rd, float jit) {
  uniform bool rain = S->bhRain > 0.5f; vec3 p = ro, v = rd; float r0 = len(ro); float E = 1; bool dead = false, out = false; vec3 er0 = ro / r0;
  if (rain) { float be = rcp(sqrt(r0)); E = 1 + be * dot(rd, er0); v = rd + er0 * be; if (E <= 0.002f) dead = true; }
  else if (r0 < 60) { float vr = dot(rd, er0); v = rd - er0 * (vr * (1 - sqrt(max(0.0f, 1 - 1 / r0)))); }
  vec3 hv = cross(p, v); float h2 = dot(hv, hv); vec3 col = S3(0); float Tr = 1;
  float gs = rain ? rcp(max(0.02f, E)) : 1.0f;   // seen frequency / frequency at infinity
  if (!rain && r0 > 60) { float b = dot(ro, rd); if (b < 0) { p = p + v * (r0 - 55 > -b ? -b - 20 : r0 - 55) ; } hv = cross(p, v); h2 = dot(hv, hv); }
  uniform int NS = rain ? 420 : 260;
  for (uniform int i = 0; i < NS; i++) { if (!dead && !out) { float r2 = dot(p, p), r = sqrt(r2); float pv = dot(p, v);
      if (rain ? (r < 1.0f && pv < 0) : (r < 1.004f)) dead = true; else if (r > 70 && pv > 0) out = true; else {
        float lv = max(0.05f, len(v)); float dt = clamp(0.10f * r * (r < 4 ? 0.6f : 1.0f), 0.03f, 4.0f); if (!rain) { if (r < 1.5f) dt = max(0.004f, 0.35f * (r - 1)) / lv; } else dt = min(dt, 0.07f * r / lv);
        if (abs(p.y) < 1.5f && r > 2.5f && r < S->bhOut + 2) dt = min(dt, 0.35f + abs(p.y)*0.6f); if (i == 0) dt *= jit;
        vec3 a = p * (-1.5f * h2 / (r2 * r2 * r)); vec3 vm = v + a * (0.5f * dt), pn = p + vm * dt; float rn2 = dot(pn, pn); vec3 an = pn * (-1.5f * h2 / (rn2 * rn2 * sqrt(rn2))); vec3 vn_ = vm + an * (0.5f * dt);
        if (p.y * pn.y < 0) { float f = p.y / (p.y - pn.y); vec3 c = p + (pn - p) * f; float al; vec3 e = discCol(S, c, norm(vm), al, gs); col = col + e * Tr; Tr *= 1 - al * 0.85f; }
        p = pn; v = vn_;
        if (rain && rn2 < 1.0f && dot(pn, vn_) > 0) { float rn = sqrt(rn2); vec3 er = p / rn; vec3 vt = v - er * dot(v, er); float lt = max(1e-9f, len(vt)); v = er * sqrt(max(0.0f, E * E + (1 / rn - 1) * h2 / rn2)) + vt * (sqrt(h2) / rn / lt); }   // exact energy and angular momentum inside
      } } }
  if (!dead) { vec3 st = stars(norm(v), S->starI) * Tr; if (rain) { float q = clamp(gs, 0.05f, 6.0f); float lum = (st.x + st.y + st.z) * 0.333f; float k = sat(1 - q); st = mix3(st, V3(lum * 1.5f, lum * 0.75f, lum * 0.35f), k * 0.9f); st = mix3(st, V3(lum * 0.8f, lum * 0.95f, lum * 1.3f), sat((q - 1) * 0.6f)); st = st * pw(q, 2.2f); if (S->bhGlow > 0) { vec3 nv = norm(v); float mw = 0.35f + 1.5f * fbm(nv * 5.0f + 3.0f, 4) * ex(-sq(nv.y * 1.6f + 0.5f * nv.x) * 5.0f); st = st + mix3(V3(1.0f, 0.42f, 0.16f), V3(0.55f, 0.75f, 1.15f), ss(0.45f, 1.5f, q)) * (S->bhGlow * mw * pw(q, 2.6f) * Tr); } } col = col + st; }
  return col;
}

// ================================================================ ground mode (metres; +z forward, y up)
static const uniform float TAUG[3] = { 0.045f, 0.105f, 0.255f };
static float seaH(uniform Scene * uniform S, float x, float z, uniform int oct) {
  float t = S->time, h = 0, a = S->seaAmp, f = 0.016f; float dx = 0.5f, dz = 0.86f;
  for (uniform int i = 0; i < oct; i++) { float qx = x * dx + z * dz, qz = -x * dz + z * dx; float n = vn2(qx * f + t * (0.55f + 0.22f * i), qz * f * 0.42f + 7.3f * i) ; float n2 = vn2(qx * f * 0.8f - t * 0.35f, qz * f * 0.5f - 3.1f * i); float k = 1 - abs(n + n2 - 1); k = k * k; h += a * (k - 0.62f); float nx = dx * 0.80f - dz * 0.60f; dz = dx * 0.60f + dz * 0.80f; dx = nx; f *= 1.83f; a *= 0.53f; }
  if (S->tsuH > 0) { float zz = z - S->tsuZ + 60 * (vn2(x * 0.0015f, 3) - 0.5f) * (S->tsuH / 60) ; float q = zz / S->tsuW; float pr = q < 0 ? ex(-q*q*9.0f) : ex(-q * 0.22f); h = h * (1 + 0.5f*pr) + S->tsuH * pr * (0.93f + 0.14f * vn2(x * 0.004f, t * 0.1f)); }
  return h;
}
static float terrH(uniform Scene * uniform S, float x, float z, uniform int oct) {
  float px = x * 0.00022f + 3.3f, pz = z * 0.00022f + 1.7f, a = 0.5f, h = 0, w = 1; for (uniform int i = 0; i < oct; i++) { float n = 1 - abs(2 * vn2(px, pz) - 1); n = n*n; h += a * n * w; w = sat(n * 1.7f); a *= 0.47f; float qx = 0.8f*px - 0.6f*pz; pz = (0.6f*px + 0.8f*pz) * 2.1f + 3.1f; px = qx * 2.1f; }
  float valley = ss(600.0f, 7000.0f, abs(x) + 0.0f * z) * 0.75f + 0.25f * ss(9000.0f, 22000.0f, z); return h * S->terrAmp * (0.10f + 1.15f * valley) - 30;
}
static vec3 skyCol(uniform Scene * uniform S, vec3 rd, uniform bool full, float jit) {
  vec3 sun = L3(S->sun); rd.y = max(rd.y, 0.004f); rd = norm(rd); vec3 o = V3(0, 1.00005f, 0); float a, b; isect(o, rd, 1.0126f, a, b); uniform int N = full ? 20 : 8;
  Atm A = atmos(o, rd, 0, b, sun, 0.00126f, 0.0003f, TAUG, 0.06f + 0.5f * S->red, N, true); vec3 col = S3(0);
  if (full) { col = stars(rd, S->starI * ss(0.06f, -0.12f, sun.y)); float m = acos(min(1.0f, dot(rd, sun))); col = col + V3(1, 0.93f, 0.82f) * (S->sunDisc * (S->sunI * 40 * ss(0.0065f, 0.0045f, m)));
    float tb = 1e9f; for (uniform int i = 0; i < S->nb; i++) { uniform Body * uniform B = &S->b[i]; float a0, b0; if (isect(S3(0) - L3(B->c), rd, B->r, a0, b0) && a0 < tb) { tb = a0; vec3 p = rd * a0; vec3 n = norm(p - L3(B->c)); col = bodyShade(S, B, p, n, rd, sun); }
      if (B->type == 6) { float al, t; vec3 c = rings(S, B, S3(0), rd, sun, tb, al, t); col = mix3(col, c, al); }
      if (B->atmo > 0) { vec3 q = (S3(0) - L3(B->c)) / B->r; uniform float H = B->type == 2 ? 0.007f : 0.0042f; if (isect(q, rd, 1 + H*7, a0, b0)) { b0 = min(b0, tb / B->r); uniform float tau[3] = { 0.055f, 0.13f, 0.30f }; Atm Q = atmos(q, rd, a0, b0, sun, H, H * 0.35f, tau, 0.02f, 8, false); col = col * Q.T + Q.L * (S->sunI * 3.4f); } } } }
  vec3 amb = V3(0.30f, 0.52f, 1.0f) * (0.020f * S->sunI * sat(sun.y * 3 + 0.15f)); col = col * A.T + (A.L * (S->sunI * 4.0f) + amb * (1 - A.T.z)) * S->skyGain;
  if (S->red > 0) { float e = ex(-rd.y * 3.5f); col = mix3(col, fireCol(0.45f + 0.55f * e + 0.25f * (fbm(V3(rd.x*3, rd.y*7, rd.z*3) + S->time * 0.05f, 4) - 0.5f)), S->red * 0.85f); }
  if (S->cloudCov > 0) { float tt = 2600 / rd.y; vec3 p = rd * tt; vec3 q = V3(p.x * 0.00022f + S->time * 0.01f, 0.5f, p.z * 0.00022f); float n = fbm(q, full ? 6 : 3); float d = ss(1 - S->cloudCov, 1.25f - S->cloudCov, n);
    if (full) { float n2 = fbm(q + V3(sun.x, 0, sun.z) * 0.12f, 4); float lit = clamp(0.55f + (n - n2) * 3.5f, 0.12f, 1.2f); vec3 st = exp3(S3(0) - L3(TAUG) * chap(1/0.00126f, sun.y)); vec3 cc = st * (S->sunI * lit * 0.75f * ss(-0.1f, 0.12f, sun.y)) + amb * 6; for (uniform int i = 0; i < S->nl; i++) cc = cc + L3(S->l[i].col) * (0.25f * ex(-3 * len(rd - norm(L3(S->l[i].p)))));
      float fog = ex(-tt / 45000); col = mix3(col, cc, d * 0.92f * fog); } else col = mix3(col, V3(0.4f,0.42f,0.45f) * S->sunI * 0.2f, d * 0.3f); }
  return col;
}
static float frontD(uniform Scene * uniform S, vec3 p, float &T) {   // advancing wall of fire and dust
  float z = p.z - S->frontZ - 260 * (vn2(p.x * 0.0011f, 1.7f) - 0.5f); uniform float sc = 1.0f / (S->frontH * 0.42f); T = 0; if (z < -S->frontH * 0.35f || p.y > S->frontH * 1.4f) return 0;
  vec3 q = V3(p.x, p.y - S->time * S->frontH * 0.10f, p.z - S->frontZ) * sc; float n = fbm(q + 5, 5); float y = p.y / S->frontH; float s = z / (S->frontH * 0.35f) - (n - 0.5f) * 2.6f - y * 0.4f; float D = ss(0.0f, 0.25f, s) * ss(0.0f, 0.3f, 1.0f - y + (n - 0.5f) * 1.6f); T = S->frontT * (0.30f + 1.05f * ex(-y * 2.6f)) * (0.15f + 1.75f * ss(0.38f, 0.75f, n)); return D;
}
static float bldH(uniform Scene * uniform S, int cx, int cz) { float hh = h1(cx, 3, cz); float dist = vn2(cx * 0.10f + 4, cz * 0.10f + 9) * 0.65f + 0.35f * vn2(cx * 0.31f, cz * 0.31f + 5); float h = S->cityH * (0.07f + 0.30f * hh * dist + 1.0f * hh*hh * sq(ss(0.30f, 0.62f, dist))); return h1(cx, 17, cz) < 0.07f ? 1.0f : h; }
static vec3 traceGround(uniform Scene * uniform S, vec3 ro, vec3 rd, float jit, float &dOut) {
  vec3 sun = L3(S->sun); vec3 st = exp3(S3(0) - L3(TAUG) * chap(1/0.00126f, sun.y)) * (S->sunI * ss(-0.02f, 0.03f, sun.y)); float t = 1e9f; vec3 col = S3(0); vec3 key = S3(0), kd = V3(0,1,0);
  if (S->nl > 0) { key = L3(S->l[0].col); kd = norm(L3(S->l[0].p)); }
  vec3 hz = skyCol(S, V3(rd.x, 0.02f, rd.z), false, jit); vec3 skyup = skyCol(S, V3(0.2f, 0.8f, -0.4f), false, jit) * 1.6f + S3(0.002f);
  if (S->terrAmp > 0) { float a = 5; bool hit = false; for (uniform int i = 0; i < 170; i++) { if (!hit && a < 60000) { vec3 p = ro + rd * a; float d = p.y - terrH(S, p.x, p.z, 7); if (d < 0.0012f * a) hit = true; else a += max(d * 0.42f, 0.0016f * a); } }
    if (hit) { t = a; vec3 p = ro + rd * a; float e = max(0.6f, a * 0.0009f); float h0 = terrH(S, p.x, p.z, 11); vec3 n = norm(V3(h0 - terrH(S, p.x + e, p.z, 11), e, h0 - terrH(S, p.x, p.z + e, 11))); float sh = 1; float s = 40; for (uniform int k = 0; k < 24; k++) { vec3 q = p + sun * s; float d = q.y - terrH(S, q.x, q.z, 5); sh = min(sh, sat(0.5f + 9 * d / s)); s *= 1.28f; }
      float sn = fbm(p * 0.004f, 4); vec3 rock = mix3(V3(0.085f,0.075f,0.068f), V3(0.19f,0.165f,0.14f), fbm(p * V3(0.004f,0.03f,0.004f), 4)); vec3 gr = V3(0.030f,0.050f,0.016f) * (0.6f + 0.9f * fbm(p * 0.05f, 3)); vec3 al = mix3(rock, gr, ss(0.66f, 0.84f, n.y) * (1 - ss(0.28f, 0.42f, p.y / S->terrAmp + (sn-0.5f)*0.3f))); al = mix3(al, V3(0.75f,0.80f,0.88f), ss(0.5f, 0.72f, n.y) * ss(0.33f, 0.47f, p.y / S->terrAmp + (sn - 0.5f) * 0.35f));
      if (S->ice > 0) al = mix3(al, V3(0.62f, 0.68f, 0.74f) * (0.55f + 0.6f * ridge(p * V3(0.0016f, 0.004f, 0.0016f), 5)), S->ice);
      col = al * (st * (sat(dot(n, sun)) * sh) + skyup * (0.5f + 0.5f*n.y) * 0.9f + key * sat(dot(n, kd))); } }
  if (S->seaAmp > 0) { float top = S->seaAmp * 1.5f + (S->tsuH > 0 ? S->tsuH * 1.15f : 0); float a = ro.y > top && rd.y < 0 ? (ro.y - top) / -rd.y : 0.5f; bool hit = false; if (rd.y < 0 || ro.y < top) { for (uniform int i = 0; i < 130; i++) { if (!hit && a < min(t, 30000.0f)) { vec3 p = ro + rd * a; float d = p.y - seaH(S, p.x, p.z, 4); if (d < 0.0009f * a + 0.01f) hit = true; else a += max(d * (S->tsuH > 0 ? 0.42f : 0.6f), 0.0012f * a + 0.02f); } }
      if (!hit && rd.y < -0.0005f) { float af = -ro.y / rd.y; if (af < t && af > 0) { a = af; hit = true; } } }
    if (hit) { t = a; vec3 p = ro + rd * a; float e = max(0.05f, a * 0.0016f); float h0 = seaH(S, p.x, p.z, 10); vec3 n = norm(V3(h0 - seaH(S, p.x + e, p.z, 10), e, h0 - seaH(S, p.x, p.z + e, 10))); n = norm(mix3(n, V3(0,1,0), sat(a / 14000) * 0.8f)); float nv = sat(-dot(n, rd)); float fr = 0.02f + 0.98f * pw(1 - nv, 5.0f); vec3 rf = rd - n * (2 * dot(n, rd)); rf.y = abs(rf.y);
      vec3 rc = skyCol(S, rf, false, jit); for (uniform int i = 0; i < S->nb; i++) { float a0, b0; if (isect(S3(0) - L3(S->b[i].c), rf, S->b[i].r, a0, b0)) { vec3 q = norm(rf * a0 - L3(S->b[i].c)); rc = rc + V3(0.25f,0.3f,0.36f) * (S->sunI * sat(dot(q, sun)) * 0.9f); } }
      float hw = S->tsuH > 0 ? sat(h0 / S->tsuH) : 0; vec3 deep = V3(0.004f,0.022f,0.034f) * 1.4f, thin = V3(0.020f,0.044f,0.046f); vec3 body = mix3(deep, thin, sat(0.12f + h0 / (S->seaAmp * 9) * (1 - hw) + 0.55f * hw * hw)) * (skyup * 3.0f + st * 0.35f + key * 0.4f); col = mix3(body, rc, fr); float sp = pw(sat(dot(rf, sun)), 180.0f); col = col + st * (sp * 5 * fr * 8); col = col + key * (pw(sat(dot(rf, kd)), 24.0f) * fr * 6);
      float cr = ss(0.55f, 1.25f, (h0 - S->tsuH * hw * 0.0f) / (S->seaAmp * 1.0f)) * (1 - ss(0.02f, 0.2f, hw)); float fm = fbm(V3(p.x * 0.25f, S->time * 0.3f, p.z * 0.25f), 5), fb = fbm(V3(p.x * 0.022f, h0 * 0.03f + S->time * 0.5f, p.z * 0.012f), 6); float foam = cr * ss(0.5f, 0.68f, fm) + ss(0.72f, 1.0f, hw + (fb - 0.5f) * 0.5f) * ss(0.30f, 0.55f, fb*0.6f+fm*0.4f) + 0.55f * ss(0.12f, 0.6f, hw) * ss(0.55f, 0.72f, (0.6f * ridge(V3(p.x * 0.011f, h0 * 0.022f - S->time * 0.25f, p.z * 0.004f), 5) + 0.4f * fbm(V3(p.x * 0.05f, h0 * 0.06f - S->time * 0.4f, p.z * 0.01f), 5))); foam *= ex(-a / 9000);
      col = mix3(col, (st * (0.25f + 0.75f * sat(dot(n, sun))) + skyup * 1.2f + key * 0.7f) * 0.62f, sat(foam)); } }
  if (S->cityH > 0) {   // boxes on a grid, 2-D DDA
    uniform float cs = 74; float tg = rd.y < 0 ? -ro.y / rd.y : 1e9f; if (tg < t) { t = tg; vec3 p = ro + rd * t; float ax = abs(fract(p.x / cs) - 0.5f), az = abs(fract(p.z / cs) - 0.5f); float rdw = ss(0.40f, 0.42f, max(ax, az)); vec3 al = mix3(V3(0.10f,0.10f,0.095f), V3(0.035f,0.035f,0.04f), rdw); float car = rdw * ss(0.86f, 0.95f, vn2(p.x * 0.18f + S->time * 1.5f * (ax > az ? 0.0f : 1.0f), p.z * 0.18f + S->time * 1.5f * (ax > az ? 1.0f : 0.0f))); col = al * (st * sat(sun.y) * 0.6f + skyup + key * 0.5f) + V3(1.0f, 0.62f, 0.28f) * (S->cityLit * (rdw * 0.05f + car * 1.2f)); }
    int cx = (int)floor(ro.x / cs), cz = (int)floor(ro.z / cs); int sx = rd.x > 0 ? 1 : -1, sz = rd.z > 0 ? 1 : -1; float ix = 1 / (abs(rd.x) < 1e-6f ? 1e-6f : rd.x), iz = 1 / (abs(rd.z) < 1e-6f ? 1e-6f : rd.z); float tx = ((cx + (sx > 0 ? 1 : 0)) * cs - ro.x) * ix, tz = ((cz + (sz > 0 ? 1 : 0)) * cs - ro.z) * iz; float dx = abs(cs * ix), dz = abs(cs * iz); bool done = false; float tc = 0;
    for (uniform int i = 0; i < 210; i++) { if (!done && tc < t) {
        float bh = bldH(S, cx, cz); float wx = 0.30f + 0.09f * h1(cx, 5, cz), wz = 0.30f + 0.09f * h1(cx, 6, cz); if (S->frontH > 0 && cz * cs > S->frontZ - 50) bh *= 0.35f;
        float ox = (h1(cx, 11, cz) - 0.5f) * 0.12f, oz = (h1(cx, 12, cz) - 0.5f) * 0.12f; float bx = (cx + 0.5f + ox) * cs, bz = (cz + 0.5f + oz) * cs; float iy = 1 / (abs(rd.y) < 1e-6f ? 1e-6f : rd.y); float a = 1e9f, b = -1e9f, x0 = 0, x1 = 0, z0 = 0, z1 = 0, y0 = 0, y1 = 0;
        for (uniform int lv = 0; lv < 3; lv++) { float hl = bh * (lv == 0 ? 0.20f + 0.75f * h1(cx, 13, cz) : (lv == 1 ? 0.92f : 1.0f)), k = lv == 0 ? 1.0f : (lv == 1 ? 0.55f + 0.3f * h1(cx, 14, cz) : 0.30f); if (lv > 0 && bh < 45) continue;
          float X0 = (bx - wx*k*cs - ro.x) * ix, X1 = (bx + wx*k*cs - ro.x) * ix, Z0 = (bz - wz*k*cs - ro.z) * iz, Z1 = (bz + wz*k*cs - ro.z) * iz, Y0 = (0 - ro.y) * iy, Y1 = (hl - ro.y) * iy; float A = max(max(min(X0,X1), min(Z0,Z1)), min(Y0,Y1)), Q = min(min(max(X0,X1), max(Z0,Z1)), max(Y0,Y1)); if (Q > A && A > 0.5f && A < a) { a = A; b = Q; x0 = X0; x1 = X1; z0 = Z0; z1 = Z1; y0 = Y0; y1 = Y1; } }
        if (b > a && a > 0.5f && a < t) { done = true; t = a; vec3 p = ro + rd * a; vec3 n; float uu; if (a == min(y0,y1)) { n = V3(0,1,0); uu = 0; } else if (a == min(x0,x1)) { n = V3(-sx,0,0); uu = p.z; } else { n = V3(0,0,-sz); uu = p.x; }
          float fl = p.y / 3.6f, wu = uu / (h1(cx, 8, cz) > 0.6f ? 1.5f : 2.6f); float win = ss(0.10f, 0.16f, fract(wu)) * ss(0.92f, 0.86f, fract(wu)) * ss(0.22f, 0.28f, fract(fl)) * ss(0.92f, 0.86f, fract(fl)); float lod = sat(a / 1700 - 0.1f); if (h1(cx, 8, cz) > 0.6f) win = ss(0.02f, 0.07f, fract(wu)) * ss(0.14f, 0.2f, fract(fl)); else if (h1(cx, 8, cz) < 0.2f) win = ss(0.30f, 0.36f, fract(fl)); win = mixf(win, 0.55f, lod); float on = h1((int)floor(wu), (int)floor(fl), cx * 31 + cz); float glassy = h1(cx, 8, cz);
          vec3 wall = mix3(V3(0.24f,0.21f,0.18f), V3(0.13f,0.15f,0.18f), glassy) * (0.7f + 0.6f * h1(cx, 9, cz)); if (n.y > 0.5f) { win = 0; wall = S3(0.07f + 0.08f * h1(cx,21,cz)) * (0.6f + 0.7f * vn(p * 0.35f)); float ac = h1((int)floor(p.x/9), 4, (int)floor(p.z/9)); wall = wall * (ac > 0.75f ? 1.9f : (ac < 0.2f ? 0.45f : 1.0f)); }
          float shd = 1; { vec3 q = p + n * 0.5f; float k = 45; for (uniform int m = 0; m < 5; m++) { vec3 r = q + sun * k; int ax = (int)floor(r.x / cs), az = (int)floor(r.z / cs); float b3 = bldH(S, ax, az) * 0.8f; if (r.y < b3 && (ax != cx || az != cz)) shd = 0.12f; k += 62; } }
          float ao = 0.45f + 0.55f * sat(p.y / 60); vec3 rf = rd - n * (2 * dot(n, rd)); vec3 refl = skyCol(S, V3(rf.x, abs(rf.y) + 0.06f, rf.z), false, jit); vec3 dif = wall * (st * (sat(dot(n, sun)) * shd) + skyup * ao * (0.6f + 0.4f*n.y) + key * (sat(dot(n, kd)) * 0.9f + 0.05f));
          float fr = 0.10f + 0.75f * pw(1 - sat(-dot(n, rd)), 3.0f); vec3 gl = refl * fr * (0.5f + 0.5f * glassy) + S3(0.004f); float lp = mixf(on > 0.62f ? 1.0f : 0.0f, 0.38f, lod); vec3 lc = mix3(V3(1.0f,0.66f,0.32f), V3(0.8f,0.9f,1.0f), h1((int)floor(fl), cx, cz) > 0.75f ? 1.0f : 0.15f); col = mix3(dif, gl + lc * (S->cityLit * lp * (0.35f + 0.9f * h1((int)floor(wu), (int)floor(fl), 5))), win); }
        if (tx < tz) { tc = tx; tx += dx; cx += sx; } else { tc = tz; tz += dz; cz += sz; } } } }
  dOut = t; if (t > 9e8f) col = skyCol(S, rd, true, jit); else { float f = ex(-t / (S->hazeKm * 1000)); col = mix3(hz, col, f); }
  if (S->frontH > 0) { float a = 0, b = min(t, 26000.0f); if (rd.z > 0) { a = max(0.0f, (S->frontZ - S->frontH * 0.6f - ro.z) / max(1e-4f, rd.z)); b = min(b, a + S->frontH * 3.2f / max(0.2f, rd.z)); if (rd.y > 0) b = min(b, (S->frontH * 1.5f - ro.y) / max(1e-4f, rd.y)); if (b > a) { uniform int N = 70; float ds = (b - a) / N; float q = a + ds * jit; float Tr = 1; vec3 L = S3(0); uniform float ke = 11.0f / S->frontH; for (uniform int k = 0; k < N; k++) { if (Tr > 0.02f) { float T; vec3 p = ro + rd * q; float D = frontD(S, p, T); if (D > 0.002f) { float al = 1 - ex(-D * ds * ke); vec3 sm = (skyup * 0.5f + st * 0.12f) * 0.18f; L = L + (fireCol(T) + sm) * (al * Tr); Tr *= 1 - al; } } q += ds; } if (Tr < 0.5f) dOut = min(dOut, 1e7f); float f = ex(-a / (S->hazeKm * 2200)); L = mix3(hz * (1 - Tr), L, f); col = col * Tr + L; } } }
  return col;
}

export void renderRows(uniform Scene * uniform S, uniform int y0, uniform int y1, uniform float img[], uniform float dep[]) {
  uniform int W = S->W, H = S->H; uniform float asp = (uniform float)W / H; uniform int nsp = S->spp;
  foreach (y = y0 ... y1, x = 0 ... W) {
    vec3 acc = S3(0); float dm = 1e9f;
    for (uniform int s = 0; s < nsp; s++) {
      float jx = fract(h1(x, y, 1 + s*7) * 0.35f + (uniform float)(s * 0.7548776662f)), jy = fract(h1(x, y, 2 + s*7) * 0.35f + (uniform float)(s * 0.5698402910f)); float jt = fract(h1(x, y, S->frame * 13 + 5) + (uniform float)s / nsp); float jd = h1(x, y, S->frame * 17 + s * 31 + 9);
      float px = (2 * (x + jx) / W - 1) , py = (1 - 2 * (y + jy) / H) / asp; float fv = mixf(S->c0.fov, S->c1.fov, jt); 
      vec3 o = mix3(L3(S->c0.o), L3(S->c1.o), jt), r = mix3(L3(S->c0.r), L3(S->c1.r), jt), u = mix3(L3(S->c0.u), L3(S->c1.u), jt), f = mix3(L3(S->c0.f), L3(S->c1.f), jt);
      vec3 rd = norm(f + r * (px * fv) + u * (py * fv)); float d = 1e9f; vec3 c;
      if (S->ground == 1) c = traceGround(S, o, rd, jd, d); else if (S->ground == 2) c = traceBH(S, o, rd, jd); else { c = traceSpace(S, o, rd, jd, d); }
      c.x = min(c.x, 60.0f); c.y = min(c.y, 60.0f); c.z = min(c.z, 60.0f); acc = acc + c; dm = min(dm, d); }
    acc = acc / nsp; int i = y * W + x; 
    #pragma ignore warning(perf)
    img[i*3] = acc.x; 
    #pragma ignore warning(perf)
    img[i*3+1] = acc.y; 
    #pragma ignore warning(perf)
    img[i*3+2] = acc.z; dep[i] = dm;
  }
}

// ---- rocks and sparks. Each has screen start/end (motion blur), pixel radius, camera depth, heat, seed.
export void drawRocks(uniform int W, uniform int H, uniform float img[], const uniform float dep[], uniform int n, const uniform float R[], const uniform float sunC[3], uniform float sunI) {
  vec3 sun = L3(sunC);
  for (uniform int k = 0; k < n; k++) { const uniform float * uniform q = &R[k * 9]; uniform float x0 = q[0], y0 = q[1], x1 = q[2], y1 = q[3], rr = q[4], z = q[5], heat = q[6], seed = q[7], gain = q[8];
    uniform float ra = max(rr, 0.75f); uniform float ext = ra * (rr > 3 ? 1.5f : 2.6f) + 1; uniform int ax = max(0, (uniform int)(min(x0,x1) - ext)), bx = min(W, (uniform int)(max(x0,x1) + ext) + 1), ay = max(0, (uniform int)(min(y0,y1) - ext)), by = min(H, (uniform int)(max(y0,y1) + ext) + 1); if (ax >= bx || ay >= by) continue;
    uniform float dx = x1 - x0, dy = y1 - y0; uniform float L = dx*dx + dy*dy; uniform float cov = min(1.0f, (rr*rr) / (ra*ra)) * gain;
    foreach (y = ay ... by, x = ax ... bx) { int i = y * W + x;
      if (dep[i] > z) { float px = x + 0.5f - x0, py = y + 0.5f - y0;
        if (rr <= 3) { float t = L > 0 ? sat((px*dx + py*dy) / L) : 0; float d2 = sq(px - dx*t) + sq(py - dy*t); float a = ex(-d2 / (ra*ra) * 1.1f) * cov / (1 + sqrt(L) / (ra * 3)); vec3 c = fireCol(heat) + V3(0.10f,0.09f,0.08f) * sunI; float o = sat(a) * (heat > 0.3f ? 0.25f : 0.9f); 
            img[i*3] = img[i*3] * (1-o) + c.x * a; img[i*3+1] = img[i*3+1] * (1-o) + c.y * a; img[i*3+2] = img[i*3+2] * (1-o) + c.z * a; }
        else { float ux = (px - dx*0.5f) / rr, uy = -(py - dy*0.5f) / rr; float r2 = ux*ux + uy*uy; if (r2 < 2.0f) { vec3 ro = V3(ux, uy, 1.6f); float t = 0.2f; bool hit = false; vec3 p; uniform vec3 sh = { seed * 7.1f, seed * 3.3f, seed * 1.7f }; uniform float ca = cos(seed * 9), sa = sin(seed * 9);
            for (uniform int m = 0; m < 26; m++) { if (!hit) { p = V3(ro.x, ro.y, ro.z - t); vec3 e = V3(p.x * 0.8f, p.y * 1.15f, p.z); float d = len(e) - 0.62f - 0.75f * (fbm(p * 1.3f + sh, 3) - 0.4f); if (d < 0.01f) hit = true; else t += d * 0.6f; } }
            if (hit && t < 3) { uniform float e = 0.04f; float d0 = fbm(p * 1.3f + sh, 3), f0 = fbm(p * 5 + sh, 3); vec3 g = V3(fbm((p + V3(e,0,0)) * 1.3f + sh, 3) - d0, fbm((p + V3(0,e,0)) * 1.3f + sh, 3) - d0, fbm((p + V3(0,0,e)) * 1.3f + sh, 3) - d0) / e; vec3 g2 = V3(fbm((p + V3(e,0,0)) * 5 + sh, 3) - f0, fbm((p + V3(0,e,0)) * 5 + sh, 3) - f0, fbm((p + V3(0,0,e)) * 5 + sh, 3) - f0) / e; vec3 nn = norm(norm(p) - g * 0.75f - g2 * 0.16f); float cr = ridge(p * 2.4f + sh, 4); vec3 c = V3(0.115f,0.10f,0.088f) * ((0.45f + 1.1f * f0) * (sat(dot(nn, sun)) * sunI + 0.03f)) + fireCol(heat * (ss(0.45f, 0.95f, cr) * 1.35f + 0.25f * heat));
              img[i*3] = c.x; img[i*3+1] = c.y; img[i*3+2] = c.z; } } } } } }
}
