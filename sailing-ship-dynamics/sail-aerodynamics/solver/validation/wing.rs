// Test only. The driver appends this file to an unchanged copy of pressure.rs.
// Bertin swept wing, mirrored across its root. SI, internal aft/starboard/up axes.
// The native matrix closes each ring 1400 m downstream. In the matched case,
// two rays leave after a chord-length leg, parallel to the incident air.
fn main() {
    let a = 4.0_f64.to_radians();
    let flow = [a.cos(), a.sin(), 0., 0., 0.];
    let wind = V(a.cos(), a.sin(), 0.);
    let span = 0.125;
    let mut wing = Vec::new();
    for i in 0..8 {
        let z = (i as f64 - 4.) * span;
        let quarter = |v: f64| V(v.abs() + 0.05, 0., v);
        let b = quarter(z);
        let p = quarter(z + span);
        let center = (p + b) * 0.5;
        let wake = wind * 1400.;
        wing.push(Cell {
            sail: 0,
            local: i,
            center,
            normal: V(0., 1., 0.),
            area: 0.2 * span,
            collocation: center + V(0.10, 0., 0.),
            ring: [p, b, b + wake, p + wake],
            response: [0.; 5],
            solo: [0.; 5],
            incidence: 0.,
        });
    }
    assert!(solve(&mut wing));
    let native: Vec<f64> = wing.iter().map(|p| gamma(p, flow)).collect();
    let kernel = |x: V, c: &Cell| {
        let [p, b, _, _] = c.ring;
        let rear = V(0.2, 0., 0.);
        let ray = wind * 1e5;
        segment(x, p + rear, p, 0.)
            + segment(x, p, b, 0.)
            + segment(x, b, b + rear, 0.)
            + segment(x, b + rear, b + rear + ray, 0.)
            + segment(x, p + rear + ray, p + rear, 0.)
    };
    // Small independent elimination for the matched-boundary reference.
    let mut mat = [[0.; 9]; 8];
    for i in 0..8 {
        for j in 0..8 {
            mat[i][j] = kernel(wing[i].collocation, &wing[j]).1;
        }
        mat[i][8] = -wind.1;
    }
    for i in 0..8 {
        let d = mat[i][i];
        assert!(d.abs() > 1e-10);
        for k in i..9 {
            mat[i][k] /= d
        }
        for j in 0..8 {
            if j == i {
                continue;
            }
            let b = mat[j][i];
            for k in i..9 {
                mat[j][k] -= b * mat[i][k]
            }
        }
    }
    let matched: Vec<f64> = mat.iter().map(|r| r[8]).collect();
    for (tag, g) in [("native_matrix", &native), ("matched_wake", &matched)] {
        let mut f = V::default();
        for j in 4..8 {
            let c = &wing[j];
            let mut u = wind;
            for k in 0..8 {
                let vel = if tag == "native_matrix" {
                    field(c.center, wing[k].ring, 0.005)
                } else {
                    kernel(c.center, &wing[k])
                };
                u = u + vel * g[k]
            }
            f = f + u.cross(c.ring[1] - c.ring[0]) * (2. * g[j]);
        }
        let force = [
            f.0 * a.cos() + f.1 * a.sin(),
            -f.0 * a.sin() + f.1 * a.cos(),
            f.2,
        ];
        let reference = [
            0.02393393354525302,
            0.02518840890512967,
            0.02510397590463146,
            0.021883109517452093,
        ];
        if tag == "matched_wake" {
            for i in 0..4 {
                assert!((g[4 + i] - reference[i]).abs() < 1e-8);
            }
            for (v, w) in force.iter().zip([
                0.00031728558358275465,
                0.02401127257606899,
                0.0013584290131677273,
            ]) {
                assert!((*v - w).abs() < 1e-8);
            }
            assert!((force[1] / 0.1 - 0.2401127257606899).abs() < 1e-8);
        } else {
            // Regression guard on the separate stock-matrix diagnostic.
            assert!((force[1] / 0.1 - 0.241296326).abs() < 1e-8);
        }
        println!("{}  {:?} {:?} {:.9}", tag, &g[4..], force, force[1] / 0.1);
    }
}
