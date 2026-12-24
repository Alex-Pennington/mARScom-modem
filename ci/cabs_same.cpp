// Temporary: cabs with separately rounded steps (the path glibc's hypot takes where the processor has no FMA), linked over libm's.
#include <cmath>
static double kernel(double ax, double ay) {
  double t1, t2, h = std::sqrt(ax * ax + ay * ay);
  if (h <= 2.0 * ay) { double d = h - ay; t1 = ax * (2.0 * d - ax); t2 = (d - 2.0 * (ax - ay)) * d; }
  else { double d = h - ax; t1 = 2.0 * d * (ax - 2.0 * ay); t2 = (4.0 * d - ay) * ay + d * d; }
  return h - (t1 + t2) / (2.0 * h);
}
extern "C" double cabs_same(double x, double y) {
  x = std::fabs(x); y = std::fabs(y);
  double ax = x < y ? y : x, ay = x < y ? x : y;
  if (!std::isfinite(ax) || ay <= ax * 0x1p-54) return ax + ay;
  return kernel(ax, ay);
}
#ifdef OVERRIDE
extern "C" double cabs(double _Complex z) { return cabs_same(__real__ z, __imag__ z); }
extern "C" double hypot(double x, double y) { return cabs_same(x, y); }
#endif
