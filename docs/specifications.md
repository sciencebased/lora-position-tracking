# **Medium Post Draft**

## **Title**

**Estimating Position with Just Two LoRa Stations (No GPS): A Practical RSSI + Log-Distance Approach for Virtual Fencing**

---

## **Subtitle (optional)**

How to use RSSI measurements from two fixed LoRa anchors to approximate a tag’s position in open fields—cheaply, mathematically, and good enough for many virtual fencing use cases.

---

## **Intro**

GPS trackers are powerful, but they are not always the best option—especially when you want to monitor assets or animals at low cost, with long battery life, and over large rural areas.

A practical alternative is to use **LoRa tags** and estimate position from **RSSI (Received Signal Strength Indicator)** measured by **two fixed LoRa stations (anchors)**.

Is it as accurate as GPS? No.
Can it be useful for **virtual fencing**, zone alerts, and approximate location tracking? Absolutely.

In this article, I’ll show:

* The **math** behind converting RSSI to distance using the **Log-Distance Path Loss Model**
* How **two LoRa stations** can estimate position in 2D
* Why this is often **much cheaper than GPS-based tracking**
* What to expect in **open-field conditions**
* How this can be applied to **virtual fencing**

---

## **1) The Idea in One Sentence**

If two fixed LoRa stations know their own coordinates and each measures the RSSI from the same LoRa tag, we can:

1. Convert RSSI → estimated distance to each station
2. Draw two circles (one around each station)
3. Compute their intersection(s) to estimate the tag position

---

## **2) RSSI to Distance with the Log-Distance Model**

A common practical formula (using a 1-meter reference) is:

[
d = 10^{\left(\frac{A - RSSI}{10n}\right)}
]

Where:

* ( d ) = estimated distance (meters)
* ( A ) = RSSI at 1 meter (reference RSSI, in dBm)
* ( RSSI ) = measured signal strength at the anchor (dBm)
* ( n ) = path-loss exponent (environment-dependent)

This is the same form shown in your image.

### Intuition

* If RSSI becomes **more negative** (weaker signal), estimated distance **increases**
* If the environment is more obstructed, (n) increases (distance estimation becomes less “optimistic”)

---

## **3) Why Two Stations Are Enough (Sometimes)**

Let the two anchors be placed at known coordinates:

* Anchor 1 at ((x_1, y_1))
* Anchor 2 at ((x_2, y_2))

From RSSI we estimate distances:

* (d_1) = distance from tag to Anchor 1
* (d_2) = distance from tag to Anchor 2

Then the tag position ((x, y)) must satisfy:

[
(x-x_1)^2 + (y-y_1)^2 = d_1^2
]

[
(x-x_2)^2 + (y-y_2)^2 = d_2^2
]

These are **two circles**.

### Important reality check

With only two anchors, in general you get:

* **2 intersection points** (most common when circles overlap)
* **1 point** (tangent)
* **0 points** (measurement noise or impossible distance combination)

So two anchors can estimate position, but often with **ambiguity** (two possible points).
That’s still useful when you have **extra constraints**, such as:

* The animal is known to be on one side of a fence line
* The area is narrow (corridor/pasture strip)
* You use the previous position to choose the physically consistent point
* You apply smoothing (Kalman filter / moving average)

---

## **4) Mathematical Demonstration (Circle Intersection)**

To prove it’s possible, let’s derive the intersection form.

Start with the two circle equations:

[
(x-x_1)^2 + (y-y_1)^2 = d_1^2
]

[
(x-x_2)^2 + (y-y_2)^2 = d_2^2
]

Subtract the second from the first. The quadratic terms cancel, leaving a **linear equation**:

[
2(x_2-x_1)x + 2(y_2-y_1)y = d_1^2 - d_2^2 - x_1^2 + x_2^2 - y_1^2 + y_2^2
]

This is the equation of a line (the radical axis), which intersects one of the circles in up to two points.

That means the system is mathematically solvable.

### Closed-form geometric solution (practical)

Let:

* (P_1=(x_1,y_1))
* (P_2=(x_2,y_2))
* (D = |P_2-P_1|) (distance between anchors)

Then define:

[
a = \frac{d_1^2 - d_2^2 + D^2}{2D}
]

[
h = \sqrt{d_1^2 - a^2}
]

The point on the anchor baseline is:

[
P_3 = P_1 + a\frac{(P_2-P_1)}{D}
]

And the two possible intersections are:

[
(x,y) = P_3 \pm h \cdot \frac{(-(y_2-y_1),, x_2-x_1)}{D}
]

So yes: **two LoRa stations + RSSI model = position estimate (with possible ambiguity).**

---

## **5) Example (Simple Numbers)**

Assume:

* Anchor 1 at ((0,0))
* Anchor 2 at ((100,0)) meters
* (A = -45) dBm (RSSI at 1 m, calibrated)
* (n = 2.2) (open field-ish estimate)

Measured RSSIs:

* Anchor 1 reads (-72) dBm
* Anchor 2 reads (-68) dBm

### Convert RSSI to distances

[
d_1 = 10^{\left(\frac{-45 - (-72)}{10(2.2)}\right)}
= 10^{\left(\frac{27}{22}\right)}
\approx 10^{1.227}
\approx 16.9 \text{ m}
]

[
d_2 = 10^{\left(\frac{-45 - (-68)}{10(2.2)}\right)}
= 10^{\left(\frac{23}{22}\right)}
\approx 10^{1.045}
\approx 11.1 \text{ m}
]

These numbers imply the tag is relatively close to both anchors, so in practice you’d place anchors farther apart or expect lower RSSI for larger fields. But the process is exactly the same for larger distances.

---

## **6) Open Field Estimates: What Accuracy Can You Expect?**

### Typical path-loss exponent (n) (rule of thumb)

* **Open field / line-of-sight:** (n \approx 2.0) to (2.4)
* **Light vegetation / mixed rural obstacles:** (n \approx 2.4) to (3.0)
* **Dense obstacles / buildings:** (n > 3)

### Why RSSI distance is noisy

RSSI is affected by:

* Antenna orientation
* Ground reflections
* Animal body absorption (if tag is attached to livestock)
* Weather/humidity
* Multipath
* Height of anchor poles

### Practical expectation (open field)

If you calibrate well:

* **Zone detection / boundary crossing:** very feasible
* **Exact coordinate precision:** limited

A realistic target for many deployments is:

* **“Good enough” geofencing** (did the tag approach or cross the virtual boundary?)
* **Approximate area localization**, not centimeter-level tracking

> If your goal is “fence zone alert” rather than “map-grade coordinates,” this method can be excellent.

---

## **7) Why This Can Be Cheaper Than GPS Tracking**

### GPS-based tracker approach usually adds:

* GPS/GNSS module cost
* More power consumption (battery drains faster)
* More complex firmware (GNSS acquisition, retry logic)
* Sometimes higher BOM and enclosure requirements

### LoRa RSSI-based approach uses:

* A simple LoRa tag (transmitter)
* Two fixed LoRa stations (can serve many tags)
* No GPS on each animal/device

### Cost logic (why it scales better)

If you monitor **many tags**, the cost of two (or a few) anchors is shared across all of them.

#### Conceptual comparison

* **GPS per tag** = cost grows linearly with every tracked unit
* **LoRa RSSI anchors** = infrastructure cost is mostly fixed; tags remain cheap

This is especially attractive for:

* Livestock herds
* Farm tools/assets
* Temporary perimeters
* Remote, battery-sensitive deployments

---

## **8) Virtual Fencing Applications (Where This Shines)**

Virtual fencing doesn’t always require exact coordinates. Often, what you really need is:

* “Is the animal **inside** or **outside** the allowed zone?”
* “Is it **approaching** the boundary?”
* “Did it **cross** a corridor/line**?”

With two anchors, you can build useful behaviors such as:

### A) Boundary proximity alerts

Estimate position or at least relative movement and trigger alerts when the tag is likely near the fence edge.

### B) Corridor monitoring

If animals move through a narrow path, two anchors can localize well enough to determine direction and crossing.

### C) Pasture-side disambiguation

When two intersection points exist, use a known fence polygon (or “allowed side”) to pick the valid point.

### D) Low-power periodic tracking

Tags transmit every few seconds/minutes; anchors compute rough location and only escalate when anomalies occur.

---

## **9) Practical Tips for Better Results**

### 1) Calibrate (A) and (n) in your real field

Do not rely only on textbook values. Measure RSSI at known distances (e.g., 5m, 10m, 20m, 50m…) and fit the model.

### 2) Mount anchors high and consistently

Pole height reduces ground effects and improves line-of-sight stability.

### 3) Smooth RSSI before converting to distance

Use:

* Moving average
* Median filter
* Exponential smoothing

### 4) Use motion continuity

If the previous estimate was near one of the two circle intersections, choose the nearest physically plausible next point.

### 5) Add a third anchor later if you need better localization

Two anchors prove feasibility and reduce cost. A third anchor improves uniqueness and robustness significantly.

---

## **10) Limitations (Be Honest in the Design)**

This method is powerful, but not magic.

* RSSI-based distance is an **approximation**
* Two anchors may give **two candidate positions**
* Accuracy degrades with multipath and obstruction
* It is not a replacement for GPS when high-precision mapping is required

But for **virtual fencing**, **zone alerts**, and **cost-sensitive rural monitoring**, it can be a very practical engineering tradeoff.

---

## **Conclusion**

Using **two LoRa stations** and the **Log-Distance RSSI model**, it is mathematically possible to estimate a tag’s position in 2D by solving the intersection of two circles.

It won’t beat GPS in precision—but it can drastically reduce cost and power usage, especially when tracking many devices across open land.

For **virtual fencing**, that tradeoff is often exactly what you need:

* long range
* low power
* lower per-tag cost
* “good enough” position awareness

If you want, I can also help you with a **Part 2** article containing:

* a **Python implementation** of the circle intersection solver
* a **LoRa calibration procedure** for estimating (A) and (n)
* a **virtual fence decision algorithm** (inside/outside + hysteresis)
