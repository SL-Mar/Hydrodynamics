//! SLMar demo pressure kernel with synthetic geometry, SI. Independent implementation of the vortex-ring
//! method. References and limits are in SOURCES.md. Axes aft, starboard, up.
//! A geometry cache contains linear responses only, never the state of a boat.
use std::cell::RefCell;
use std::f64::consts::PI;
use std::ops::{Add, Mul, Sub};
const C: usize = 6;
const H: usize = 8;
const S: usize = C * H;
const RHO: f64 = 1.225;
const OUT: usize = 8 + S;
const RAD: f64 = PI / 180.;
#[derive(Clone, Copy, Debug, Default)]
struct V(f64, f64, f64);
impl Add for V {
    type Output = Self;
    fn add(self, b: V) -> V {
        V(self.0 + b.0, self.1 + b.1, self.2 + b.2)
    }
}
impl Sub for V {
    type Output = Self;
    fn sub(self, b: V) -> V {
        V(self.0 - b.0, self.1 - b.1, self.2 - b.2)
    }
}
impl Mul<f64> for V {
    type Output = Self;
    fn mul(self, k: f64) -> V {
        V(self.0 * k, self.1 * k, self.2 * k)
    }
}
impl V {
    fn dot(self, b: V) -> f64 {
        self.0 * b.0 + self.1 * b.1 + self.2 * b.2
    }
    fn cross(self, b: V) -> V {
        V(
            self.1 * b.2 - self.2 * b.1,
            self.2 * b.0 - self.0 * b.2,
            self.0 * b.1 - self.1 * b.0,
        )
    }
    fn len(self) -> f64 {
        self.dot(self).sqrt()
    }
    fn heel(self, s: f64, c: f64) -> V {
        V(self.0, c * self.1 + s * self.2, c * self.2 - s * self.1)
    }
}
#[derive(Clone, Copy)]
struct Surface {
    rig: Option<[f64; 6]>,
    jib: bool,
    fraction: f64,
    angle: f64,
}
impl Surface {
    // Fictional test rig with a three metre foretriangle base.
    fn point(self, h: f64, t: f64) -> V {
        let a = self.angle;
        let d = self.fraction;
        let (sn, cs) = a.sin_cos();
        let chord = if let Some([_, main, jib, ..]) = self.rig {
            if self.jib {
                jib * (1. - h)
            } else {
                main * (1. - h) * (1. + 0.4 * h)
            }
        } else if self.jib {
            4.00 * (1. - h)
        } else {
            3.50 * (1. - h) * (1. + 0.4 * h)
        };
        let camber = if self.rig.is_some() {
            if self.jib {
                0.08
            } else {
                0.06
            }
        } else if self.jib {
            0.08
        } else {
            0.06
        };
        let y = a.signum() * camber * (PI * t).sin() * (1.12 - 0.25 * t) * chord;
        if let Some([span, _, _, run, rise, _]) = self.rig {
            if !self.jib {
                let x = chord * t;
                return V(
                    -0.5 + x * cs - y * sn,
                    x * sn + y * cs,
                    2.0 + d * (span * h + 0.05 * t * (1. - h)),
                );
            }
            let (st, ct) = run.atan2(rise).sin_cos();
            let x = chord * t * ct;
            let z = run.hypot(rise) * h + chord * t * st + 0.15 * t * (1. - h);
            let aft = d * (x * cs - y * sn);
            return V(
                -0.5 - run + aft * ct + z * st,
                d * (x * sn + y * cs),
                1.0 + z * ct - aft * st,
            );
        }
        if self.jib {
            let (st, ct) = 3.0_f64.atan2(10.0).sin_cos();
            let x = chord * t * ct;
            let z = 10.44030650891055 * h + chord * t * st + 0.15 * t * (1. - h);
            let aft = d * (x * cs - y * sn);
            V(
                -3.5 + aft * ct + z * st,
                d * (x * sn + y * cs),
                1.0 + z * ct - aft * st,
            )
        } else {
            let x = chord * t;
            V(
                -0.5 + x * cs - y * sn,
                x * sn + y * cs,
                2.0 + d * (10.00 * h + 0.05 * t * (1. - h)),
            )
        }
    }
}
#[derive(Clone)]
struct Cell {
    sail: usize,
    local: usize,
    center: V,
    normal: V,
    area: f64,
    collocation: V,
    ring: [V; 4],
    response: [f64; 5],
    solo: [f64; 5],
    incidence: f64,
}
// Finite segment Biot-Savart law with a small regularising core at the wake.
fn segment(p: V, a: V, b: V, core: f64) -> V {
    let r = p - a;
    let t = p - b;
    let d = b - a;
    let v = r.cross(t);
    let z = v.dot(v) + core * core * d.dot(d);
    if z < 1e-22 {
        return V::default();
    }
    v * ((d.dot(r) / r.len().max(1e-10) - d.dot(t) / t.len().max(1e-10)) / (4. * PI * z))
}
fn field(p: V, ring: [V; 4], core: f64) -> V {
    let [a, b, c, d] = ring;
    segment(p, a, b, core)
        + segment(p, b, c, core)
        + segment(p, c, d, core)
        + segment(p, d, a, core)
}
fn panels(g: [f64; 4], rig: Option<[f64; 6]>) -> Vec<Cell> {
    let mut cells = Vec::new();
    for sail in 0..2 {
        if g[sail] <= 0.001 {
            continue;
        }
        let surf = Surface {
            rig,
            jib: sail == 1,
            fraction: g[sail],
            angle: g[sail + 2] * RAD,
        };
        // Fixed wake leaves each leech 11 degrees off the chord. Geometry is frozen
        // during the steady solve. The downstream closure is 1,400 m away.
        let theta = surf.angle + surf.angle.signum() * 11. * RAD;
        let wake = V(theta.cos(), theta.sin(), 0.) * 1400.;
        for i in 0..H {
            let p = |j: f64, t: f64| surf.point((i as f64 + j) / H as f64 * 0.999, t / C as f64);
            for k in 0..C {
                let t = k as f64;
                let (a, b, c, d) = (p(0., t), p(1., t), p(1., t + 1.), p(0., t + 1.));
                let av = (c - a).cross(b - d) * (-0.5);
                let area = av.len();
                let normal = av * (1. / area);
                let x = p(0., t + 0.25);
                let y = p(1., t + 0.25);
                let (z, w) = if k + 1 == C {
                    (y + wake, x + wake)
                } else {
                    (p(1., t + 1.25), p(0., t + 1.25))
                };
                let collocation = (p(0., t + 0.75) + p(1., t + 0.75)) * 0.5;
                let chord = p(0.5, C as f64) - p(0.5, 0.);
                cells.push(Cell {
                    sail,
                    local: i * C + k,
                    center: (a + b + c + d) * 0.25,
                    area,
                    normal,
                    collocation,
                    ring: [x, y, z, w],
                    response: [0.; 5],
                    solo: [0.; 5],
                    incidence: chord.1.atan2(chord.0),
                });
            }
        }
    }
    cells
}
fn incident(p: V, u: [f64; 5]) -> V {
    V(
        u[0] + u[4] * p.1,
        u[1] - u[3] * p.2 + u[4] * p.0,
        u[2] + u[3] * p.1,
    )
}
fn solve(cells: &mut [Cell]) -> bool {
    let n = cells.len();
    let stride = n + 5;
    let mut mat = vec![0.; n * stride];
    for (i, p) in cells.iter().enumerate() {
        let row = &mut mat[i * stride..(i + 1) * stride];
        for (j, q) in cells.iter().enumerate() {
            row[j] = p.normal.dot(field(
                p.collocation,
                q.ring,
                if p.sail == q.sail { 0.005 } else { 0.28 },
            ))
        }
        for j in 0..5 {
            let mut unit = [0.; 5];
            unit[j] = 1.;
            row[n + j] = -p.normal.dot(incident(p.collocation, unit));
        }
    }
    // Partial pivoting. Five RHS allow fast, exact updates for changing velocity.
    for k in 0..n {
        let mut pivot = k;
        for i in k + 1..n {
            if mat[i * stride + k].abs() > mat[pivot * stride + k].abs() {
                pivot = i
            }
        }
        let den = mat[pivot * stride + k];
        if !den.is_finite() || den.abs() < 1e-10 {
            return false;
        }
        for j in k..stride {
            mat.swap(k * stride + j, pivot * stride + j)
        }
        let (head, tail) = mat.split_at_mut((k + 1) * stride);
        let top = &head[k * stride..];
        for row in tail.chunks_exact_mut(stride) {
            let s = row[k] / den;
            for (v, w) in row[k..].iter_mut().zip(&top[k..]) {
                *v -= s * w
            }
        }
    }
    for k in (0..n).rev() {
        let row = &mat[k * stride..(k + 1) * stride];
        for j in 0..5 {
            let mut r = row[n + j];
            for i in k + 1..n {
                r -= row[i] * cells[i].response[j]
            }
            cells[k].response[j] = r / row[k];
        }
    }
    true
}
fn smooth(x: f64) -> f64 {
    let t = x.clamp(0., 1.);
    t * t * (3. - 2. * t)
}
fn gamma(p: &Cell, flow: [f64; 5]) -> f64 {
    p.response.iter().zip(flow).map(|(x, y)| x * y).sum()
}
fn evaluate(cells: &[Cell], flow: [f64; 5], heel: f64, out: &mut [f64], rho: f64) {
    let (s, c) = heel.sin_cos();
    let mut weight = [0.; 2];
    let mut pitch = 0.;
    // Shed the influence of a sail as it luffs or enters separated flow.
    let mut coupling = [0.; 2];
    for p in cells.iter().step_by(S) {
        let rel = p.incidence.signum() * flow[1].atan2(flow[0]) / RAD;
        let alpha = rel - p.incidence.abs() / RAD;
        coupling[p.sail] =
            smooth((alpha + 1.) / 11.) * smooth(rel / 12.) * (1. - smooth((alpha - 16.) / 27.));
    }
    let mut prev = 0.;
    out.fill(0.);
    for p in cells {
        let u = incident(p.center, flow);
        let solo: f64 = p.solo.iter().zip(flow).map(|(x, y)| x * y).sum();
        let a = solo + coupling[1 - p.sail] * (gamma(p, flow) - solo);
        let delta = if p.local % C == 0 { a } else { a - prev };
        prev = a;
        let line = p.ring[1] - p.ring[0];
        let q = 0.5 * rho * u.dot(u);
        let raw = rho * delta * u.cross(line).dot(p.normal) / p.area;
        let side = p.incidence.signum();
        // Use the mean rig-plane wind to classify separation, not the roll-rate
        // impulse at a moving panel. That impulse is in the circulation solve.
        let rel = side * flow[1].atan2(flow[0]);
        let alpha = rel - p.incidence.abs();
        // Empirical transition outside attached flow. Limits are estimates.
        let fill = smooth((alpha / RAD + 1.) / 11.) * smooth(rel / RAD / 12.);
        let attached = fill * (1. - smooth((alpha / RAD - 16.) / 27.));
        let vn = p.normal.dot(u);
        let bluff = 0.5 * rho * 1.25 * vn * vn.abs();
        let pressure =
            attached * raw.clamp(-4. * q, 4. * q) + (1. - attached) * bluff * (0.08 + 0.92 * fill);
        let f = p.normal * (pressure * p.area);
        let r = p.center.heel(s, c);
        let w = f.heel(s, c);
        let v = &mut out[p.sail * OUT..(p.sail + 1) * OUT];
        v[0] -= w.0;
        v[1] += w.1;
        v[2] += w.2;
        v[3] += r.1 * w.0 - r.0 * w.1;
        pitch += r.0 * w.2 - r.2 * w.0;
        v[4] += r.2 * w.1 - r.1 * w.2;
        let m = f.len();
        weight[p.sail] += m;
        v[5] -= r.0 * m;
        v[6] += r.1 * m;
        v[7] += r.2 * m;
        // Positive delta-p is towards the set of the sail on either tack.
        v[8 + p.local] = pressure * side;
    }
    // Store the point on the resultant central axis closest to the load
    // centroid. Moments, including the remaining free couple, are not discarded.
    let f = V(
        out[0] + out[OUT],
        out[1] + out[OUT + 1],
        out[2] + out[OUT + 2],
    );
    let moment = V(-out[4] - out[OUT + 4], pitch, out[3] + out[OUT + 3]);
    let mut centre = V::default();
    if weight[0] + weight[1] > 0. {
        centre = V(
            out[5] + out[OUT + 5],
            out[6] + out[OUT + 6],
            out[7] + out[OUT + 7],
        ) * (1. / (weight[0] + weight[1]));
    }
    if f.len() > 1. {
        centre = centre + f.cross(moment - centre.cross(f)) * (1. / f.dot(f));
    }
    out[OUT * 2..].copy_from_slice(&[centre.0, centre.1, centre.2, pitch]);
    for (v, m) in out.chunks_exact_mut(OUT).zip(weight) {
        if m > 0. {
            for x in &mut v[5..8] {
                *x /= m
            }
        }
    }
}
type Cache = std::collections::VecDeque<([f64; 4], Option<[f64; 6]>, Vec<Cell>)>;
thread_local! {static CACHE:RefCell<Cache>=RefCell::new(Cache::new());}
/// Input fractions, signed main and genoa angles in degrees, apparent flow
/// (forward, starboard), heel, roll rate, yaw rate. Output SI per sail:
/// forward, starboard, up, yaw, heel, load centroid XYZ, 8x6 delta-p. Final four entries: combined central axis XYZ and pitch.
/// Safety: callers provide separate valid arrays of the stated lengths.
#[no_mangle]
pub unsafe extern "C" fn slmar_v1(input: *const f64, n: usize, output: *mut f64, m: usize) -> i32 {
    run(input, n, output, m, None)
}

/// Evaluate one parameterised two-sail case. See ABI.md for the geometry convention.
///
/// # Safety
/// Supply separate valid arrays of 6, 9 and 116 doubles respectively.
#[no_mangle]
pub unsafe extern "C" fn slmar_rig_v2(
    rig: *const f64,
    count: usize,
    input: *const f64,
    n: usize,
    output: *mut f64,
    m: usize,
) -> i32 {
    if rig.is_null() || count != 6 {
        return -1;
    }
    let mut geometry = [0.; 6];
    geometry.copy_from_slice(std::slice::from_raw_parts(rig, count));
    if geometry.iter().any(|v| !v.is_finite() || *v <= 0.) {
        return -2;
    }
    run(input, n, output, m, Some(geometry))
}

unsafe fn run(
    input: *const f64,
    n: usize,
    output: *mut f64,
    m: usize,
    rig: Option<[f64; 6]>,
) -> i32 {
    if input.is_null() || output.is_null() || n != 9 || m != OUT * 2 + 4 {
        return -1;
    }
    let a = std::slice::from_raw_parts(input, n);
    if a.iter().any(|x| !x.is_finite()) || a[0].min(a[1]) < 0. || a[0].max(a[1]) > 1.000001 {
        return -2;
    }
    let key = [a[0], a[1], a[2], a[3]];
    let out = std::slice::from_raw_parts_mut(output, m);
    let flow = [-a[4], a[5] * a[6].cos(), a[5] * a[6].sin(), a[7], a[8]];
    CACHE.with(|store| {
        let mut cache = store.borrow_mut();
        let hit = cache.iter().position(|(g, profile, _)| {
            *profile == rig && g.iter().zip(key).all(|(x, y)| x.to_bits() == y.to_bits())
        });
        if let Some(i) = hit {
            cache.swap(0, i)
        } else {
            let mut p = panels(key, rig);
            for part in p.chunks_mut(S) {
                if !solve(part) {
                    return -3;
                }
                for cell in part {
                    cell.solo = cell.response
                }
            }
            if p.len() > S && !solve(&mut p) {
                return -3;
            }
            if cache.len() >= 256 {
                cache.pop_back();
            }
            cache.push_front((key, rig, p));
        }
        evaluate(&cache[0].2, flow, a[6], out, rig.map_or(RHO, |r| r[5]));
        if out.iter().all(|v| v.is_finite()) {
            0
        } else {
            -4
        }
    })
}
