---
title: "無人機螺旋槳選型：直徑、螺距與效率，靜推力測試怎麼做"
titleEn: "Drone Propeller Selection: Diameter, Pitch and Propeller Efficiency"
date: "2026-12-05"
slug: drone-propeller-selection-diameter-pitch-efficiency
series: drone
draft: true
tags: ["無人機開發 52 週", "螺旋槳選型", "螺旋槳", "靜推力測試", "振動", "propeller efficiency"]
excerpt: "無人機螺旋槳選型：用槳盤負載算直徑和效率的關係，用槳葉負載看葉片數，再講靜推力測試要量哪五個量、怎麼算 g/W 和 FM。附本週無人機新聞。"
excerptEn: "Drone propeller selection: diameter, pitch, disk loading, blade loading, and a static thrust test plan to measure propeller efficiency in g/W and FM."
coverImage: "__BASE__assets/images/drone/w49-disk-loading.png"
---

**摘要：** 螺旋槳是整台無人機最便宜的零件之一，卻決定了懸停要花多少電、機架會被什麼頻率敲，所以螺旋槳選型值得花一點時間算。這篇從槳上那兩個數字講起，用動量理論算槳盤負載，解釋為什麼大槳比較省、又為什麼不能一直加大；接著用槳葉負載看葉片數，最後是靜推力測試要量什麼、怎麼換算成可以比較的數字，順便預告 1× 和槳葉通過頻率。後半是本週無人機新聞與下週看點。

**Summary:** The propeller is one of the cheapest parts on a drone, yet it sets how much power hover costs and which frequencies hammer the frame, so propeller selection deserves some math. This post starts from the two numbers printed on a prop, uses momentum theory to explain disk loading (why bigger props are more efficient, and why you can't just keep going bigger), looks at blade count through blade loading, and ends with a static thrust test plan for measuring propeller efficiency and a first look at 1× and blade-pass vibration. The second half covers this week's drone news and what to watch next.

---

## 開場：從機架那一端，換到槳這一端｜Opening: From the Frame Side to the Prop Side

[上一篇談機架](__BASE__2026/11/drone-frame-design-carbon-fiber-stiffness-vibration.html)時，我假設懸停 6,000 rpm，算出馬達一倍頻 100 Hz、雙葉槳的槳葉通過頻率 200 Hz，再拿去跟機臂的共振頻率比。那個 6,000 rpm 是我隨手設的。真正決定它的，是你選的螺旋槳。

槳選大一點，懸停轉速會往下掉，省電，但振動頻率也跟著往下，可能剛好掉到機臂的共振帶上。槳選小一點，轉速高、反應快，可是同樣的重量要花更多電。螺旋槳選型說穿了是在耗電、反應和振動之間挑一個你能接受的點，單看「效率最高」那一欄會選錯。

[〈推重比怎麼抓〉](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html)裡我引過 ArduPilot 文件的提醒：不要相信製造商的推力曲線（[ArduPilot 調參前設定](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)）。這篇把「那要怎麼自己量」的基本做法講清楚。

In [the frame post](__BASE__2026/11/drone-frame-design-carbon-fiber-stiffness-vibration.html) I assumed a 6,000 rpm hover, which gave a 100 Hz motor 1× and a 200 Hz two-blade pass frequency to compare against arm resonance. I picked that 6,000 rpm out of thin air. What actually sets it is the propeller.

Go bigger and hover rpm drops: less power, but the vibration frequencies drop too, possibly right into the arm's resonance band. Go smaller and rpm goes up and response gets quicker, but the same weight costs more power. Propeller selection comes down to picking a point between power, response and vibration that you can live with; sort by "highest efficiency" alone and you'll pick wrong.

In [the thrust-to-weight post](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html) I quoted ArduPilot's warning not to trust manufacturer thrust curves ([ArduPilot: Setting Up for Tuning](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)). This post covers the basics of measuring it yourself.

---

## 1. 槳上那兩個數字：直徑和螺距｜The Two Numbers on the Prop: Diameter and Pitch

APC 的命名規則寫得很清楚：槳上用「X」隔開的兩個數字，第一個是直徑（英寸），第二個是螺距，單位是「每轉前進幾英寸」（[APC：Propeller Nomenclature](https://www.apcprop.com/wp-content/uploads/2023/05/APC-Propeller-Nomenclature.pdf)）。所以 10×4.5 就是直徑 10 英寸、螺距 4.5 英寸。

螺距可以想成槳在一種「不打滑」的理想狀態下，每轉一圈往前鑽多遠。用它可以算一個「螺距速度」：螺距 × 轉速。10×4.5 在 6,000 rpm 時，螺距速度是 4.5 × 0.0254 × 6,000 ÷ 60 ≈ 11.4 m/s。多旋翼懸停時機身沒有前進，這個數字沒有直接意義，但它告訴你：同樣的轉速下，螺距越大，每片葉子咬的空氣越多，馬達要出的扭力也越大。

APC 的 Annie Torres 在《Model Aviation》2021 年 3 月號的訪談裡給過兩條經驗法則（[Model Aviation](https://www.modelaviation.com/common-questions-apc-propellers)）：

- 懸停和特技適合低螺距比的槳（她舉的例子是 13×4），要高速則用螺距接近直徑的槳。
- 直徑加 1 英寸、螺距減 1 英寸，馬達負載大致不變；12×6 的負載約等於 11×7。

我會把第二條當成換槳時的「負載守恆」粗估：機架尺寸卡住直徑時，想要更多推力只能加螺距，但馬達的扭力負擔一樣會上去。

APC's naming rule is simple: two numbers separated by an "X," the first being diameter in inches and the second pitch in inches per revolution ([APC: Propeller Nomenclature](https://www.apcprop.com/wp-content/uploads/2023/05/APC-Propeller-Nomenclature.pdf)). A 10×4.5 is 10 inches across with 4.5 inches of pitch.

Think of pitch as how far the prop would screw forward in one turn with no slip. Multiply by rpm and you get "pitch speed": a 10×4.5 at 6,000 rpm gives 4.5 × 0.0254 × 6,000 ÷ 60 ≈ 11.4 m/s. A hovering multirotor isn't moving forward, so the number has no direct meaning there, but it tells you that at the same rpm, more pitch means each blade bites more air and the motor has to supply more torque.

Annie Torres of APC gave two rules of thumb in a March 2021 Model Aviation interview ([Model Aviation](https://www.modelaviation.com/common-questions-apc-propellers)):

- Hovering and aerobatics suit a low pitch ratio (her example was a 13×4); high speed wants pitch close to diameter.
- One inch more diameter with one inch less pitch keeps the motor load about the same; a 12×6 loads like an 11×7.

I use the second one as a rough "load conservation" check: when the frame caps your diameter, more thrust has to come from pitch, and the motor's torque burden goes up just the same.

---

## 2. 為什麼大槳比較省：槳盤負載｜Why Bigger Props Save Power: Disk Loading

動量理論把螺旋槳想成一片理想的「致動盤」。懸停時，產生推力 T 所需的理想功率是（[Momentum theory](https://en.wikipedia.org/wiki/Momentum_theory)、[Disk loading](https://en.wikipedia.org/wiki/Disk_loading)）：

**P_ideal = T^1.5 / √(2ρA)**

其中 ρ 是空氣密度，A 是槳盤面積（π D²/4）。T/A 就是槳盤負載（disk loading）。把式子改寫一下，每瓦能換到的推力是：

**T / P_ideal = √(2ρ / (T/A))**

這就是大槳省電的原因：同樣的推力，槳盤越大，負載越低，每瓦推力越多。推力固定時，理想功率跟直徑成反比。

下面是一組**示範計算，不是實測**：一台 2.0 kg 的四軸，懸停時每顆槳出 0.5 kgf（4.90 N），海平面 ρ = 1.225 kg/m³。

| 槳徑｜Diameter | 槳盤負載｜Disk loading | 誘導速度｜Induced velocity | 理想功率／顆｜Ideal power per rotor | 理想 g/W｜Ideal g/W |
|---|---|---|---|---|
| 7 in | 197 N/m² | 9.0 m/s | 44.0 W | 11.4 |
| 10 in | 97 N/m² | 6.3 m/s | 30.8 W | 16.2 |
| 13 in | 57 N/m² | 4.8 m/s | 23.7 W | 21.1 |
| 15 in | 43 N/m² | 4.2 m/s | 20.5 W | 24.3 |

這張表是理論上限。真實的槳有葉片阻力、葉尖損失、尾流旋轉，實際軸功率會比理想值大。兩者的比值叫 figure of merit（FM）：

**FM = P_ideal / P_軸功率**

FM 沒辦法查表，要自己量（第 4 節）。另外，馬達和電調還有自己的損失，電池端看到的功率又比軸功率再大一截。

那為什麼不一直加大？我會看三件事：

- **機架尺寸。** 槳徑決定軸距，軸距決定機架重量和剛性，又回到上一篇的問題。
- **反應速度。** 大槳轉動慣量大，馬達要更久才改變轉速。多旋翼靠改轉速控制姿態，這會拖慢反應（這是我的判斷，實際影響要看馬達扭力餘裕）。
- **轉速和振動。** 如果兩支槳的推力係數差不多，推力 T ∝ n²D⁴，懸停轉速大約跟 D² 成反比。假設 10 英寸槳懸停 6,000 rpm，換成 13 英寸只剩約 3,550 rpm，一倍頻從 100 Hz 掉到約 59 Hz，雙葉槳通過頻率從 200 Hz 掉到約 118 Hz。上一篇示範算的機臂頻率在 64 到 150 Hz 之間，這下剛好撞進去。

最後這點我覺得最常被忽略：換槳之後，機架要回頭再算一次。

![螺旋槳選型：槳盤負載與理想效率，同樣每顆 0.5 kgf 推力，7、10、13、15 英寸槳的理想 g/W（11.4、16.2、21.1、24.3），公式 T/P = √(2ρ/DL)（理論上限，非實測）｜Disk loading vs ideal propeller efficiency at 0.5 kgf per rotor for 7, 10, 13 and 15 inch props (ideal g/W 11.4, 16.2, 21.1, 24.3), formula T/P = √(2ρ/DL) (theoretical upper bound, not measured)](__BASE__assets/images/drone/w49-disk-loading.png)

Momentum theory treats the prop as an ideal actuator disk. In hover, the ideal power to make thrust T is ([Momentum theory](https://en.wikipedia.org/wiki/Momentum_theory), [Disk loading](https://en.wikipedia.org/wiki/Disk_loading)):

**P_ideal = T^1.5 / √(2ρA)**

where ρ is air density and A is disk area (πD²/4). T/A is the disk loading. Rearranged, thrust per watt is **T/P_ideal = √(2ρ/(T/A))**. That's why big props save power: same thrust, bigger disk, lower loading, more thrust per watt. At fixed thrust, ideal power scales with 1/D.

The table above is a **demo calculation, not a measurement**: a 2.0 kg quad, 0.5 kgf (4.90 N) per rotor in hover, sea-level ρ = 1.225 kg/m³. It's a theoretical ceiling. Real blades have profile drag, tip losses and swirl, so shaft power is higher. The ratio is the figure of merit, **FM = P_ideal / P_shaft**, and you have to measure it (section 4). Motor and ESC losses then sit on top of that.

So why not keep going bigger? Three things I check:

- **Frame size.** Diameter sets the wheelbase, which sets frame mass and stiffness, back to last week's problem.
- **Response.** Bigger props have more inertia, so the motor takes longer to change speed. Multirotors steer by changing speed, so response suffers (my judgment; how much depends on the motor's torque margin).
- **RPM and vibration.** If two props have similar thrust coefficients, T ∝ n²D⁴, so hover rpm scales roughly with 1/D². If a 10-inch prop hovers at 6,000 rpm, a 13-inch one drops to about 3,550 rpm: the 1× falls from 100 Hz to about 59 Hz and two-blade pass from 200 Hz to about 118 Hz, right inside the 64–150 Hz arm frequencies from last week's demo.

That last point gets missed the most: change the prop, rerun the frame numbers.

---

## 3. 葉片數和槳葉負載｜Blade Count and Blade Loading

槳盤負載看的是整片圓盤，槳葉負載看的是每片葉子有多累。直升機界常用的指標是 C_T/σ，σ 是實度（solidity），也就是葉片面積占槳盤面積的比例：σ = Nc/(πR)，N 是葉片數、c 是平均弦長、R 是半徑（[Rotor solidity](https://en.wikipedia.org/wiki/Rotor_solidity)、[NASA NDARC Theory](https://rotorcraft.arc.nasa.gov/Publications/files/NDARCTheory_v1_6_938.pdf)）。

NASA 2024 年一份旋翼設計技術報告引用 Leishman 的說法：C_T/σ 大約有 0.12 的上限，因為這個比值反映的是整片葉子的平均升力係數，再往上翼型就失速了（[NASA TM-20240002116](https://ntrs.nasa.gov/api/citations/20240002116/downloads/Fundamental_Proprotor_Design_Considerations_v2.pdf)）。

這裡有個容易踩的坑：直升機的 C_T 定義是 T/(ρA(ΩR)²)，螺旋槳資料（例如 UIUC 資料庫）用的是 T/(ρn²D⁴)。換算下來，旋翼定義 = 螺旋槳定義 × 4/π³ ≈ 0.129 倍。拿 UIUC 的數字去對 0.12，會差將近八倍。

這個概念對多旋翼的意義是：

- **直徑被機架卡住時，加葉片或加寬弦長是在加 σ。** 同樣推力，每片葉子負擔變小，比較不容易失速。代價是葉片表面積變大，阻力也變大。
- **APC 的經驗法則：** 葉形和螺距不變時，三葉槳約等於直徑 90% 的雙葉槳，四葉約 84%（[Model Aviation](https://www.modelaviation.com/common-questions-apc-propellers)）。
- **小槳不是縮小版的直升機旋翼。** 雷諾數低很多，UIUC 資料庫就列了一篇專門研究小槳雷諾數效應的論文（[UIUC Propeller Data Site](https://m-selig.ae.illinois.edu/props/propDB.html)）。0.12 可以當方向，不要當成小槳的設計值。

Disk loading looks at the whole disk; blade loading looks at how hard each blade works. The rotorcraft metric is C_T/σ, where solidity σ is blade area over disk area: σ = Nc/(πR), with N blades, mean chord c and radius R ([Rotor solidity](https://en.wikipedia.org/wiki/Rotor_solidity), [NASA NDARC Theory](https://rotorcraft.arc.nasa.gov/Publications/files/NDARCTheory_v1_6_938.pdf)).

A 2024 NASA technical memorandum cites Leishman: C_T/σ tops out around 0.12, because the ratio reflects the blade's average lift coefficient, and beyond that the airfoils stall ([NASA TM-20240002116](https://ntrs.nasa.gov/api/citations/20240002116/downloads/Fundamental_Proprotor_Design_Considerations_v2.pdf)).

One trap: the rotorcraft C_T is T/(ρA(ΩR)²), while propeller data such as UIUC's uses T/(ρn²D⁴). The rotor version equals the propeller version × 4/π³ ≈ 0.129. Compare a UIUC number directly with 0.12 and you're off by nearly a factor of eight.

What it means for multirotors:

- **When the frame caps diameter, more blades or wider chord raise σ.** Each blade carries less, so it's further from stall. The cost is more wetted area and more drag.
- **APC's rule of thumb:** with the same blade shape and pitch, a three-blade prop is about 90% the diameter of an equivalent two-blade, a four-blade about 84% ([Model Aviation](https://www.modelaviation.com/common-questions-apc-propellers)).
- **Small props aren't scaled-down helicopter rotors.** Reynolds numbers are much lower; the UIUC database lists a paper devoted to Reynolds number effects in small propellers ([UIUC Propeller Data Site](https://m-selig.ae.illinois.edu/props/propDB.html)). Treat 0.12 as a direction, not a design value for small props.

---

## 4. 靜推力測試：要量什麼、怎麼算｜Static Thrust Testing: What to Measure, What to Compute

廠商推力表最大的問題是你不知道它怎麼量的。自己量的話，Tyto Robotics 的建議是同時記錄五個量：電壓、電流、推力、扭力、轉速（[Tyto Robotics：How to Measure Brushless Motor Efficiency](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)）。我會再加上氣溫和氣壓，因為密度會變。

有了這些，就能算出：

- **軸功率** P = Q × ω（扭力 × 角速度，ω = 2πn）。
- **槳的效率（g/W）** = 推力 ÷ 軸功率。這是只看槳的數字。
- **系統效率（g/W）** = 推力 ÷ (V × I)。這是馬達、電調、槳一起的數字。
- **推力與功率係數**：C_T = T/(ρn²D⁴)、C_P = P/(ρn³D⁵)，n 用每秒轉數（[UIUC Propeller Data Site](https://m-selig.ae.illinois.edu/props/propDB.html)）。換算成係數之後，不同天、不同轉速的數據才能放在一起比。
- **FM** = T^1.5 / (P × √(2ρA))。拿第 2 節的理想值去比，就知道這支槳離理論上限多遠。

如果只量推力、不量扭力，就只能算系統效率，分不出是槳不好還是馬達不好。Tyto 的文章也提到，系統效率等於槳的效率乘以馬達效率，連換電調都會改變它。

量測時我會注意這幾點：

- **槳裝成推式（pusher）。** Tyto 說氣流反過來吹向治具，結果可能差 3% 到 20%（[Tyto Robotics：Recommended Propeller Setup](https://www.tytorobotics.com/blogs/articles/recommended-propeller-setup-for-static-thrust-tests)）。
- **離牆、離地、離桌子遠一點。** 一樣是 Tyto 的建議。實機上機臂就在槳下面，Tyto 也提醒機臂會影響實際推力。
- **油門一階一階加，每階等幾秒穩定再取樣。**
- **低負載區的數字別太當真。** Tyto 另一篇做馬達效率圖的文章提到，效率低於 50% 的區段誤差可達 3 個百分點，因為那裡扭力和功率都很小（[Tyto Robotics：Drone Motor Mapping](https://www.tytorobotics.com/blogs/articles/drone-motor-mapping-without-a-dynamometer)）。
- **同一支槳量兩次。** UIUC 拿自己的數據跟 Ohio State 用不同方法量的數據比，吻合得不錯（[UIUC](https://m-selig.ae.illinois.edu/props/propDB.html)），但你自己的治具有沒有重現性，要自己驗。

另外一個很實用的上限：APC 的建議最高轉速，多旋翼（MR）槳是 105,000 ÷ 直徑（英寸）（[APC：RPM Limits](https://www.apcprop.com/technical-information/rpm-limits/)）。我算了一下，這等於把葉尖速度限在 π × 0.0254 × 105,000 ÷ 60 ≈ 140 m/s，大約 0.41 馬赫，跟槳的大小無關。所以這條公式其實是在限葉尖速度。

![靜推力測試要量的五個量與換算公式：軸功率、槳的 g/W、系統 g/W、C_T、C_P、FM，以及 1× 與槳葉通過頻率（只放定義與公式）｜Static thrust test: five quantities to log and the formulas for shaft power, prop g/W, system g/W, C_T, C_P, FM, plus 1× and blade-pass frequencies (definitions and formulas only)](__BASE__assets/images/drone/w49-static-test.png)

The trouble with manufacturer thrust tables is you don't know how they were measured. If you measure yourself, Tyto Robotics recommends logging five things at once: voltage, current, thrust, torque and rpm ([Tyto Robotics: How to Measure Brushless Motor Efficiency](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)). I add air temperature and pressure, because density moves.

From those you get shaft power P = Q × ω; prop efficiency in g/W = thrust ÷ shaft power; system efficiency in g/W = thrust ÷ (V × I); the coefficients C_T = T/(ρn²D⁴) and C_P = P/(ρn³D⁵) with n in rev/s ([UIUC Propeller Data Site](https://m-selig.ae.illinois.edu/props/propDB.html)), which let you compare data from different days and speeds; and FM = T^1.5 / (P × √(2ρA)), which tells you how far the prop sits from the ideal in section 2.

Measure thrust without torque and you only get system efficiency, with no way to tell a bad prop from a bad motor. Tyto also notes that system efficiency is prop efficiency times motor efficiency, and even swapping the ESC changes it.

What I watch while testing:

- **Mount the prop as a pusher.** Tyto says blowing the other way into the fixture can shift results by 3–20% ([Tyto Robotics: Recommended Propeller Setup](https://www.tytorobotics.com/blogs/articles/recommended-propeller-setup-for-static-thrust-tests)).
- **Keep clear of walls, floor and benches.** Also Tyto's advice. On the real aircraft the arm sits under the prop, and Tyto notes the arm changes thrust in flight.
- **Step the throttle and let each step settle a few seconds before sampling.**
- **Don't trust the low-load region much.** Another Tyto article on motor mapping found up to 3 percentage points of error below 50% efficiency, where torque and power are small ([Tyto Robotics: Drone Motor Mapping](https://www.tytorobotics.com/blogs/articles/drone-motor-mapping-without-a-dynamometer)).
- **Test the same prop twice.** UIUC compared its data against Ohio State measurements taken a different way and found good agreement ([UIUC](https://m-selig.ae.illinois.edu/props/propDB.html)), but your own rig's repeatability is yours to prove.

One more handy limit: APC's suggested maximum rpm for multirotor (MR) props is 105,000 ÷ diameter in inches ([APC: RPM Limits](https://www.apcprop.com/technical-information/rpm-limits/)). Work it out and that caps tip speed at π × 0.0254 × 105,000 ÷ 60 ≈ 140 m/s, about Mach 0.41, regardless of size. The formula is really a tip-speed limit.

---

## 5. 預告：1× 和槳葉通過頻率｜Preview: 1× and Blade-Pass Frequency

選完槳，振動的頻率也就跟著定了：

- **1×（一倍頻）= rpm ÷ 60。** 每轉一圈出現一次的力會落在這裡，最典型的是槳不平衡，馬達軸彎或槳座偏心也是。
- **槳葉通過頻率 = N × rpm ÷ 60**，N 是葉片數。ArduPilot 的文件說，多旋翼最大的振動來源通常是槳葉掃過機臂（[ArduPilot：Vibration Damping](https://ardupilot.org/copter/docs/common-vibration-damping.html)）。雙葉換三葉，這條線就從 2× 跳到 3×。

ArduPilot 的濾波文件寫得更直接：多旋翼幾乎所有振動都來自馬達轉速和它的諧波，諧波陷波 `INS_HNTCH_HMNCS` 最多可以開到基頻的 16 倍；文件也提醒每個陷波都吃 CPU，開三個諧波通常是安全的（[ArduPilot：Harmonic Notch](https://ardupilot.org/copter/docs/common-imu-notch-filtering.html)）。

這一段先點到為止。這兩條線在日誌裡長什麼樣、怎麼調陷波，之後會專門寫一篇。

Once the prop is chosen, the vibration frequencies follow:

- **1× = rpm ÷ 60.** Anything that pushes once per revolution lands here, prop imbalance most of all, plus bent shafts or off-center adapters.
- **Blade-pass frequency = N × rpm ÷ 60**, with N blades. ArduPilot's docs say the largest vibration source on a copter is usually the blades passing over the arms ([ArduPilot: Vibration Damping](https://ardupilot.org/copter/docs/common-vibration-damping.html)). Go from two blades to three and that line jumps from 2× to 3×.

ArduPilot's filtering page is blunter: on multicopters virtually all vibration comes from motor rotation and its harmonics. The harmonic notch `INS_HNTCH_HMNCS` can go up to 16× the base frequency; the docs warn every notch costs CPU and say three harmonics is usually safe ([ArduPilot: Harmonic Notch](https://ardupilot.org/copter/docs/common-imu-notch-filtering.html)).

That's all for now. What these lines look like in a log and how to tune notches deserves its own post later.

---

## 6. 選槳前的檢查清單｜Checklist Before You Pick a Prop

- **先算槳盤負載。** 用第 2 節的公式代你的重量和槳徑，看理想 g/W 落在哪。
- **機架卡住直徑，就看螺距和葉片數。** 記得 APC 的經驗法則：直徑少 1 吋、螺距多 1 吋，負載差不多。
- **算懸停轉速和 1×、槳葉通過頻率，跟機臂頻率比。**
- **量扭力，不要只量推力。** 才分得出槳和馬達。
- **推式安裝、離牆、記氣溫氣壓。**
- **檢查轉速上限。** APC MR 槳是 105,000 ÷ 直徑。

- **Work out disk loading first.** Plug your weight and diameter into section 2 and see where ideal g/W lands.
- **If the frame caps diameter, look at pitch and blade count.** Remember the APC rule: one inch less diameter, one inch more pitch, about the same load.
- **Estimate hover rpm, 1× and blade-pass, and compare with arm frequency.**
- **Measure torque, not just thrust.** It's how you separate prop from motor.
- **Pusher mount, clear of walls, log temperature and pressure.**
- **Check the rpm limit.** For APC MR props it's 105,000 ÷ diameter.

---

## 工程師重點｜Engineer's Takeaways

1. **槳盤負載決定效率上限。** 理想功率 P = T^1.5/√(2ρA)，推力固定時跟直徑成反比；真實值再除以 FM。
   **Disk loading sets the efficiency ceiling.** P = T^1.5/√(2ρA), inversely proportional to diameter at fixed thrust; divide by FM for reality.
2. **大槳省電，但轉速和振動頻率會往下掉。** 換槳要回頭檢查機臂共振。
   **Bigger props save power, but rpm and vibration frequencies drop.** Recheck arm resonance after a prop change.
3. **靜推力測試要量扭力。** 有扭力才算得出槳的 g/W、C_P 和 FM。
   **Measure torque in static tests.** Without it you can't get prop g/W, C_P or FM.

---

## 下週預告｜Next Week

下一篇我想接著談無刷馬達：KV、極數和效率圖。這篇講的扭力和轉速，到時候會變成挑馬達的依據。｜Next I want to cover brushless motors: KV, pole count and efficiency maps. The torque and rpm from this post become the basis for choosing a motor.

---

## 本週無人機大新聞｜This Week's Big Drone News

### 1. 勁蜂四型首飛：Kratos 與中科院公布九鵬測試結果｜Mighty Hornet IV Flies: Kratos and NCSIST Report Jiupeng Test

Kratos 12/4（美國時間）發布新聞稿，和中科院共同宣布「勁蜂四型」（Mighty Hornet IV）10 月初在九鵬基地完成首次任務，高度、速度、航程、續航和終端攻擊角度都超過要求，最後以終端俯衝命中模擬目標（[Kratos 新聞稿](https://www.kratosdefense.com/newsroom/kratos-and-taiwans-ncsist-achieve-successful-first-mighty-hornet-iv-mission-in-taiwan)）。勁蜂四型以 Kratos 的 Firejet（MQM-178）靶機改裝，搭配中科院的光學感測器、彈頭與導控通訊；雙方目標是向台灣大量交付（[自由軍武頻道](https://def.ltn.com.tw/article/breakingnews/5664081)）。

靶機改攻擊機，最大的好處是機體和產線都已經存在。我比較好奇的是「大量」到底多大，以及中科院那幾個次系統的產能跟不跟得上。

Kratos announced on December 4 (US time), jointly with Taiwan's NCSIST, that the Mighty Hornet IV completed its first mission at the Jiupeng range in early October, exceeding requirements for altitude, speed, range, endurance and terminal attack angle and finishing with a terminal dive onto a simulated target ([Kratos](https://www.kratosdefense.com/newsroom/kratos-and-taiwans-ncsist-achieve-successful-first-mighty-hornet-iv-mission-in-taiwan)). It's a modified Firejet (MQM-178) target drone with NCSIST's optical sensor, warhead and guidance/communications; the goal is delivery in quantity to Taiwan ([Liberty Times Defense](https://def.ltn.com.tw/article/breakingnews/5664081)).

Turning a target drone into a strike drone means the airframe and production line already exist. What I want to know is how big "quantity" is, and whether NCSIST's subsystems can keep pace.

### 2. 國防預算初審：無人機案成為刪凍焦點，59 案保留｜Taiwan Defense Budget First Review: Drone Items in Focus, 59 Items Held

立法院外交及國防委員會 12/2 初審國防部預算，當天完成陸軍、海軍第一輪，合計 79 案凍結、2 案減列、45 案暫時保留。國民黨立委馬文君針對無人機、反無人機與無人載具提 23 案，擬減列約 20.6 億元、凍結約 142.5 億元，當天 12 案凍結、10 案保留、1 案照列；其中包括陸軍以國防創新小組（DIO）模式少量採購的地面無人運輸載具、多軸旋翼遊蕩彈藥（[自由時報](https://news.ltn.com.tw/news/politics/breakingnews/5661033)）。12/3 續審，空軍 2,928.9 萬元的「軍事營區無人載具巡查試行驗證案」也被提案刪減，最後保留（[自由時報](https://news.ltn.com.tw/news/politics/breakingnews/5661570)）。軍聞社說，631 案公開預算完成第一輪，59 案保留，最快兩週後第二輪（[軍聞社](https://mna.mnd.gov.tw/news/detail/?UserKey=fc5afa0f-c844-4a54-9b87-b46084eb8bc8)）。

空軍在會中說明，這個巡查案不是 DIO 案，重點是巡檢程序：以前的小型無人機要全程手動飛，這次改成預設路徑自動飛。

我在意的是 DIO 那類「先少量買、做效益評估」的案子。這種案子金額不大，卻是國內廠商拿到第一筆部隊回饋的地方，整案刪掉，傷的是迭代速度。

The Foreign and National Defense Committee began its first-round review of the defense budget on December 2. After the Army and Navy portions, 79 items were frozen, 2 cut and 45 held. KMT legislator Ma Wen-chun filed 23 motions on drones, counter-drone systems and unmanned vehicles, seeking about NT$2.06 billion in cuts and NT$14.25 billion in freezes; that day 12 were frozen, 10 held and 1 passed as proposed. They included small Army purchases under the Defense Innovation Office (DIO) model for evaluation, such as unmanned ground transport vehicles and multirotor loitering munitions ([Liberty Times](https://news.ltn.com.tw/news/politics/breakingnews/5661033)). On December 3, an NT$29.289 million Air Force trial for unmanned base patrols also drew cut motions and was held ([Liberty Times](https://news.ltn.com.tw/news/politics/breakingnews/5661570)). The Military News Agency said the first round of 631 public items is done, with 59 held for a second round as early as two weeks later ([MNA](https://mna.mnd.gov.tw/news/detail/?UserKey=fc5afa0f-c844-4a54-9b87-b46084eb8bc8)).

The Air Force explained that the patrol trial isn't a DIO item and is about procedure: its small drones have been flown fully by hand, and this trial flies them on preset routes.

The DIO-style "buy a few, evaluate" items are what I watch. They're small, but they're where local makers get their first feedback from units. Cutting them whole slows the iteration loop.

### 3. 松山機場疑似無人機，暫停起降 15 分鐘｜Suspected Drone Halts Taipei Songshan Airport for 15 Minutes

12/2 晚間 8:48，松山機場接獲機師通報復興北路上空疑似有無人機，機場暫停起降到 9:03，影響 4 架次。民航局表示天色昏暗，無法確認亮點身分，目前無從開罰（[TVBS](https://news.tvbs.com.tw/life/4060377)）。

這件事技術上的重點是「確認不了」。光靠目視通報，晚上幾乎不可能判斷是不是無人機，更別說找到操作者。我猜 Remote ID 執法和機場周邊的偵測設備，會被這種事件推著往前走。

At 8:48 pm on December 2, a pilot reported a suspected drone over Fuxing North Road near Taipei Songshan Airport. Operations paused until 9:03, affecting four flights. The CAA said it was too dark to identify the light, so there's no basis for a fine yet ([TVBS](https://news.tvbs.com.tw/life/4060377)).

The technical point is "couldn't confirm." Visual reports at night can barely tell whether it was a drone, let alone find the operator. My guess is that Remote ID enforcement and airport detection get pushed forward by incidents like this.

### 4. Archer 完成收購 Boeing 的 Wisk、Insitu、SkyGrid｜Archer Closes Purchase of Boeing's Wisk, Insitu and SkyGrid

Archer 12/2 宣布完成收購 Wisk、SkyGrid 和 Insitu，Boeing 以取得 Archer 股權作為對價，成為最大股東。新聞稿說，三家公司帶來近 200 萬小時的自主飛行時數、超過 3,500 架在役無人機，以及年營收超過 2 億美元、橫跨 35 國的國防業務（公司自述）；Wisk 和 SkyGrid 併入空中計程車與 AI 部門，Insitu 相對獨立運作（[Archer 新聞稿](https://www.investors.archer.com/news/news-details/2026/Archer-Closes-Acquisition-of-Boeings-Wisk-Insitu-and-SkyGrid-Adding-Significant-Revenue-Generating-Operations-to-Its-Business/default.aspx)）。

一家 eVTOL 新創，接手做了幾十年無人機的 Insitu。我猜真正值錢的是飛行數據和國防客戶關係，不是機型本身。

Archer said on December 2 that it closed its acquisition of Wisk, SkyGrid and Insitu, with Boeing taking an equity stake and becoming its largest shareholder. Per the release, the three bring nearly two million autonomous flight hours, more than 3,500 fielded UAS and a defense business with over $200 million in annual revenue across 35 countries (company figures); Wisk and SkyGrid join the air taxi and AI unit while Insitu runs more independently ([Archer](https://www.investors.archer.com/news/news-details/2026/Archer-Closes-Acquisition-of-Boeings-Wisk-Insitu-and-SkyGrid-Adding-Significant-Revenue-Generating-Operations-to-Its-Business/default.aspx)).

An eVTOL startup now owns Insitu, which has been building drones for decades. My guess is the real value is the flight data and defense customer relationships, not the airframes.

### 5. Vector Defense 交出 Drone Dominance 第二階段首批無人機｜Vector Defense Delivers First Drone Dominance Phase II Drones

猶他州 Vector Defense 12/3 慶祝在美國國防部 Drone Dominance Gauntlet 第二階段的首批交機，州長 Cox 到廠參觀還親手組了一架。執行長說現場看到的約是首批訂單的一半，大約 5,000 架無人機和 5,000 套配套的「halo」（[Deseret News](https://www.deseret.com/business/2026/12/04/cox-drones-vector-military-utah/)）。報導也提到 Drone Dominance 是一個兩年、11 億美元的計畫。

執行長說「如果不能量產，創新就沒有意義」。跟[上一篇](__BASE__2026/11/drone-frame-design-carbon-fiber-stiffness-vibration.html)提到的台灣委製、商購案重啟放在一起看，量產能力已經是評分項目了。

Utah's Vector Defense marked its first deliveries under Phase II of the DoD's Drone Dominance Gauntlet on December 3, with Governor Cox touring the plant and building a drone. The CEO said what was on display was about half the initial order, roughly 5,000 drones and 5,000 associated "halos" ([Deseret News](https://www.deseret.com/business/2026/12/04/cox-drones-vector-military-utah/)). The report describes Drone Dominance as a two-year, $1.1 billion program.

The CEO's line, "Innovation is absolutely irrelevant if you don't have the ability to manufacture at scale," fits with Taiwan's procurement restart from [the last post](__BASE__2026/11/drone-frame-design-carbon-fiber-stiffness-vibration.html): production capacity is now part of the score.

### 本週短訊｜Briefs

- 陸軍辦理下半年無人機訓測評鑑，把 Altius-600M 攻擊型無人機納入，重點是任務整備、目標辨識和「雙機協同攻擊」（[中央社](https://tw.news.yahoo.com/%E9%99%B8%E8%BB%8D%E7%84%A1%E4%BA%BA%E6%A9%9F%E8%A9%95%E9%91%91-altius-600m%E9%A9%97%E8%AD%89%E9%9B%99%E6%A9%9F%E5%8D%94%E5%90%8C%E6%94%BB%E6%93%8A-051555851.html)）。｜Taiwan's Army added the Altius-600M to its drone evaluation, focusing on two-aircraft coordinated attack.
- Elroy Air 12/2 完成與 SPAC 合併，募得約 1.75 億美元，12/3 在 Nasdaq 掛牌；Chaparral 設計載重 500 磅以上、航程最遠 450 英里，由 Kratos 生產（[Business Wire](https://www.businesswire.com/news/home/20261202599024/en/Elroy-Air-and-Inflection-Point-Acquisition-Corp.-VII-Complete-Business-Combination)）。｜Elroy Air closed its SPAC merger with about $175M raised and listed on Nasdaq December 3.
- Speedbird 12/1 宣布取得葡萄牙 ANAC 依 EASA SORA 2.5 核發的 SAIL III 授權，可在每平方公里最多 5 萬人的都會區飛 BVLOS 醫院配送；公司稱是歐盟首例（[dronenr](https://dronenr.com/2026/12/04/speedbird-sail-iii-hospital-drone-portugal/)）。｜Speedbird got a SAIL III authorization in Portugal for BVLOS hospital deliveries over dense urban areas.
- Elbit 11/30 實彈展示 Iron Hawk 攔截無人機，前臂大小的四軸，靠外部雷達和光電引導，水平射程數百公尺（[Breaking Defense](https://breakingdefense.com/2026/12/elbit-unveils-iron-hawk-drone-interceptor-for-mobile-forces-and-site-defense/)）。｜Elbit demonstrated its Iron Hawk quadcopter interceptor on November 30.
- 法國 DGA 11/30 說，下單約兩個月後，11 月開始交付國產 Gobi Zephyr 攔截無人機；以撞擊摧毀目標、半徑 10 公里、時速最高 350 公里（[The Defense Post](https://thedefensepost.com/2026/11/30/france-gets-first-homegrown-gobi-zephyr-interceptor-drones-two-months-after-order/)）。｜France began receiving Gobi Zephyr interceptors in November, two months after ordering.
- 科威特與 EOS 約 4.83 億美元的全國反無人機合約修約後生效，24 個月分期交付，EOS 仍在申請出口許可（[Air Defense Wire](https://airdefensewire.com/kuwaits-483m-eos-counter-drone-contract-comes-into-force-after-amendment/)）。｜Kuwait's ~$483M EOS counter-drone contract is now in force.
- 美國空軍 AFWERX 以 TACFI 擴大 Base Operations 的基地反無人機分析案，最多 200 萬美元、到 2028 年初（[DefenseScoop](https://defensescoop.com/2026/12/04/afwerx-counter-drone-analytics-prototype-base-operations/)）。｜AFWERX expands a counter-drone analytics prototype by up to $2M.

---

## 下週可能發展｜What to Watch Next Week

- **12/7（一）FAA Part 108（BVLOS）法定期限。** 最終規則 7/10 起在白宮 OIRA 審查，AvWeb 12/3 報導時還沒公布；12/7 是法定期限，不是公布日（[AvWeb](https://avweb.com/aviation-news/faa-deadline-part-108-approaches/)）。｜**Dec 7:** Part 108's statutory deadline; still under OIRA review since July 10 as of AvWeb's Dec 3 report; it is not a publication date.
- **12/7 DIU 長程打擊挑戰提案截止**（美東時間）。｜**Dec 7:** submissions close for DIU's Extended Range Strike Gauntlet II.（[DIU](https://www.diu.mil/work-with-us/submit-solution/PROJ00725)）
- **接下來兩週：國防預算第二輪。** 59 案保留，軍聞社說最快兩週後逐案討論。｜**Next two weeks:** Taiwan's defense budget second round on 59 held items.（[軍聞社](https://mna.mnd.gov.tw/news/detail/?UserKey=fc5afa0f-c844-4a54-9b87-b46084eb8bc8)）
- **再過幾天，12/15 海軍 280 架垂直起降無人機開標。**｜**Dec 15:** bids open for the Navy's 280 VTOL drones.（[自由軍武頻道](https://def.ltn.com.tw/article/breakingnews/5643200)）

---

**Albert｜無人機工程師｜Drone Engineer**

履歷｜Resume：[cwliao.com](https://cwliao.com)

連載頁｜Series：[無人機開發 52 週｜Drone Dev in 52 Weeks](__BASE__series/drone/index.html)
