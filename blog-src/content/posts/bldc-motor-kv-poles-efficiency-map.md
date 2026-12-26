---
title: "無刷馬達入門：KV、極數與效率圖，挑馬達前先算這幾個數"
titleEn: "BLDC Motors: KV, Poles and Efficiency Maps for Drone Builders"
date: "2026-12-12"
slug: bldc-motor-kv-poles-efficiency-map
series: drone
draft: false
tags: ["無人機開發 52 週", "無刷馬達", "BLDC motor KV", "馬達效率", "釹鐵硼磁鐵", "供應鏈"]
excerpt: "無刷馬達入門：KV 和扭力常數其實是同一個數字，極數決定電調要換相多快，銅損鐵損決定效率圖長什麼樣，最後談釹鐵硼磁鐵的供應風險。附本週無人機新聞。"
excerptEn: "BLDC motor KV explained: KV vs torque constant, pole count and eRPM, copper and iron losses, reading efficiency maps, and NdFeB magnet supply risk."
coverImage: "__BASE__assets/images/drone/w50-efficiency-map.png"
---

**摘要：** 選馬達時，大家第一眼看 KV，第二眼看最大推力，效率圖常常沒人打開。這篇把無刷馬達拆成幾個量：KV 和扭力常數的關係、極數跟電氣頻率、銅損和鐵損各自在什麼條件下變大，再用一個簡單模型畫出效率圖，看懸停點落在哪。最後談磁鐵：釹鐵硼的高溫等級靠重稀土，而重稀土的出口現在要許可證。後半是本週無人機新聞與下週看點。

**Summary:** When people pick a motor they look at KV first, max thrust second, and rarely open the efficiency map. This post breaks a BLDC motor into a few quantities: how KV relates to the torque constant, how pole count sets electrical frequency, and when copper and iron losses grow. Then it uses a simple model to draw an efficiency map and see where hover lands. It ends with magnets: high-temperature NdFeB grades rely on heavy rare earths, and those now need export licenses. The second half covers this week's drone news and what to watch next.

---

## 開場：槳選好了，接下來是誰去轉它｜Opening: The Prop Is Chosen, Now Something Has to Spin It

[上一篇談螺旋槳](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)最後留了一個示範計算：10 吋槳、每顆 0.5 kgf，理想功率大約 30.8 W，再除以 FM 才是真正的軸功率。那篇停在槳軸上。軸的另一頭是馬達，它決定這些瓦數要從電池拉多少電流、在線圈裡燒掉多少。

這篇把無刷馬達拆成讀者可以自己算的幾個量：KV、扭力常數、極數、銅損、鐵損，最後組成一張效率圖。讀完你會知道，為什麼同一顆定子換不同 KV，懸停效率幾乎一樣；也會知道 KV 選太低時，卡住你的通常是電池電壓，扭力反而還有剩。

In [the propeller post](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html) I ended with a demo calculation: a 10-inch prop at 0.5 kgf per rotor needs about 30.8 W of ideal power, and you divide by FM to get real shaft power. That post stopped at the prop shaft. On the other side of the shaft is the motor, which decides how much current those watts pull from the battery and how much of it turns into heat in the windings.

This post breaks a brushless motor into quantities you can compute yourself: KV, torque constant, pole count, copper loss and iron loss, and then assembles them into an efficiency map. You'll learn why the same stator wound for different KV gives almost the same hover efficiency, and why picking KV too low doesn't make the motor "weak" so much as it runs you out of voltage.

---

## 1. KV 和扭力常數是同一件事｜KV and the Torque Constant Are the Same Thing

KV 的定義是空載時每伏特多少 rpm。MIT 的 Mark Drela 寫過一份很短的一階馬達模型，只用四個常數：電阻 R、空載電流 i₀、轉速常數 KV、扭力常數 KQ（[Drela：First-Order DC Electric Motor Model](https://web.mit.edu/drela/Public/web/qprop/motor1_theory.pdf)）。模型只有兩條式子：

**v = Ω/KV + i·R**　　**Q = (i − i₀)/KQ**

第一條說端電壓等於反電動勢加上線圈壓降；第二條說扭力跟「扣掉空載電流後的電流」成正比。Drela 在同一份文件裡用能量守恆證明，單位一致時 KQ 必須等於 KV。

換成常見單位，扭力常數 Kt（N·m/A）= 60 / (2π × KV)。這是**公式換算**：KV 900 的馬達，Kt 約 0.0106 N·m/A，也就是每安培電流大約出 0.0106 N·m 的扭力。KV 越低，每安培的扭力越大，這就是「低 KV 配大槳」這句老話的來源。

我的判斷是，這句話容易被誤讀成「低 KV 比較有力」。同一顆定子，KV 低是因為繞的圈數多，每安培扭力大，但線比較細、電阻比較高，要的電壓也比較高。力氣從哪裡來，要看下一節的馬達常數。

KV is no-load rpm per volt. MIT's Mark Drela wrote a short first-order motor model with four constants: resistance R, zero-load current i₀, speed constant KV and torque constant KQ ([Drela: First-Order DC Electric Motor Model](https://web.mit.edu/drela/Public/web/qprop/motor1_theory.pdf)). The whole model is two equations:

**v = Ω/KV + i·R**　　**Q = (i − i₀)/KQ**

Terminal voltage is back-EMF plus the resistive drop; torque is proportional to current minus the zero-load current. Drela shows from energy conservation that KQ must equal KV when the units are consistent.

In everyday units, the torque constant Kt (N·m/A) = 60 / (2π × KV). As a **formula conversion**: a 900 KV motor has Kt of about 0.0106 N·m/A. Lower KV means more torque per amp, which is where "low KV for big props" comes from.

My judgment is that people misread this as "low KV is stronger." On the same stator, low KV comes from more turns: more torque per amp, but thinner wire, higher resistance and a higher voltage requirement. Where the strength actually comes from is the next section.

---

## 2. 真正比力氣的是馬達常數 Km｜Motor Constant Km Is What Measures Strength

維基百科「Motor constants」條目把馬達常數定義成 Km = τ / √P，τ 是扭力、P 是線圈的電阻損耗；條目也說 Km 跟繞線無關，只要用同一種導線材料：6 圈雙股並繞跟 12 圈單股相比，KV 變兩倍，Km 不變（[Wikipedia：Motor constants](https://en.wikipedia.org/wiki/Motor_constants)）。

用 Drela 的模型可以算給你看。下面是**示範計算，不是實測**，馬達參數是我假設的：

- 馬達 A：KV 900、R = 0.060 Ω、i₀ = 0.8 A。
- 馬達 B：同一顆定子改繞成 KV 600。圈數變 1.5 倍、線截面變 1/1.5，所以 R 變 1.5² 倍 = 0.135 Ω；i₀ 代表的損耗扭力不變，換成電流要乘 600/900，變 0.53 A。
- 負載沿用上一篇：10 吋槳、每顆 0.5 kgf、懸停 6,000 rpm。假設 FM = 0.6，軸功率約 30.8 ÷ 0.6 ≈ 51.3 W，扭力 Q = P/Ω ≈ 0.082 N·m。
- 4S 電池用標稱 14.8 V；「油門」用 v ÷ 14.8 粗估，忽略電調損失和電池壓降。

| 項目｜Item | 馬達 A（KV 900） | 馬達 B（KV 600） |
|---|---|---|
| 懸停電流｜Hover current | 8.5 A | 5.7 A |
| 懸停所需電壓｜Hover voltage | 7.2 V | 10.8 V |
| 懸停油門（粗估）｜Hover throttle (rough) | 約 48% | 約 73% |
| 懸停效率｜Hover efficiency | 84% | 84% |
| 推力 2 倍所需電壓｜Voltage for 2× thrust | 10.4 V | 15.6 V |
| 4S 標稱電壓夠不夠｜Enough on 4S nominal? | 夠，約 70% 油門 | 不夠 |

兩顆馬達懸停效率一樣，這不是巧合：Km 一樣，銅損 i²R 在同一個扭力下就一樣（都是 4.3 W）。差別在電壓和電流怎麼分配。KV 600 用比較少的電流、比較高的電壓；問題出在要兩倍推力時，轉速要拉到 √2 倍、扭力要兩倍（假設 C_T、C_P 不變），需要的電壓超過 4S 能給的。

這張表（示範計算）裡的「2 倍推力」對應的是[〈推重比怎麼抓〉](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html)裡那個 2:1 的起點。KV 選太低，馬達不是沒有扭力，是電池電壓推不到那個轉速。這是我覺得最值得記住的一點：**KV 是拿來配電池電壓和槳的，效率主要由定子大小決定。**

Wikipedia's "Motor constants" entry defines Km = τ / √P, where τ is torque and P is resistive power loss, and says Km is winding-independent as long as the same conductor is used: 6 turns with two parallel wires instead of 12 single turns doubles KV while Km stays the same ([Wikipedia: Motor constants](https://en.wikipedia.org/wiki/Motor_constants)).

Drela's model lets you see it. The table above is a **demo calculation, not a measurement**, with motor parameters I assumed: Motor A is 900 KV, R = 0.060 Ω, i₀ = 0.8 A. Motor B is the same stator rewound to 600 KV: 1.5× the turns at 1/1.5 the wire cross-section, so R goes up by 1.5² to 0.135 Ω, and i₀ (a loss torque expressed as current) scales by 600/900 to 0.53 A. The load comes from the last post: a 10-inch prop at 0.5 kgf, 6,000 rpm hover. Assuming FM = 0.6, shaft power is about 30.8 ÷ 0.6 ≈ 51.3 W and torque Q = P/Ω ≈ 0.082 N·m. I use 14.8 V nominal for 4S and treat "throttle" as v ÷ 14.8, ignoring ESC losses and battery sag.

Both motors hover at the same efficiency in this demo calculation, and that's not luck: same Km means the same copper loss i²R at the same torque (4.3 W in both cases). What changes is the split between voltage and current. The 600 KV motor uses less current and more voltage. The catch comes at 2× thrust: rpm has to rise by √2 and torque doubles (assuming constant C_T and C_P), and the voltage needed is more than 4S can supply.

In that demo table, 2× thrust lines up with the 2:1 starting point in [the thrust-to-weight post](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html). With KV too low, the motor still has torque; the battery just can't push it to that rpm. If I had to keep one line from this section: **KV matches the motor to battery voltage and prop; efficiency mostly comes from stator size.**

![無刷馬達 KV 對照：同一顆定子繞成 KV 900 與 KV 600，懸停效率都是 84%，但推力 2 倍時 KV 600 需要 15.6 V，超過 4S 標稱 14.8 V（示範計算，非實測）｜BLDC motor KV comparison: the same stator wound for 900 KV and 600 KV hovers at 84% efficiency in both cases, but 600 KV needs 15.6 V for 2× thrust, above the 14.8 V 4S nominal (demo calculation, not measured)](__BASE__assets/images/drone/w50-kv-compare.png)

---

## 3. 極數：電調眼中的轉速是軸轉速的七倍｜Pole Count: The ESC Sees Seven Times the Shaft Speed

很多多軸馬達的規格會寫 12N14P：12 個定子槽、14 顆磁鐵。ArduPilot 的 ESC 遙測文件說，SERVO_BLH_POLES 一般就是馬達裡磁鐵的數量，預設 14，小馬達可能是 12；它用這個數把電調回報的電氣轉速換成真正的軸轉速（[ArduPilot：ESC Telemetry](https://ardupilot.org/copter/docs/common-esc-telemetry.html)）。Betaflight 的 RPM 濾波說明也一樣：電調回報 eRPM，飛控用極數換成 RPM，常見 5 吋馬達是 14 極，所以那是預設值（[Betaflight：DShot RPM Filtering](https://betaflight.com/docs/wiki/guides/current/DSHOT-RPM-Filtering)）。

換算很簡單：極對數 = 極數 ÷ 2，eRPM = RPM × 極對數，電氣頻率 = eRPM ÷ 60。**示範計算**：14 極馬達懸停 6,000 rpm，eRPM 是 42,000，電氣頻率 700 Hz。上一篇的槳一倍頻是 100 Hz，馬達裡面卻是每秒 700 個電氣週期。

這個數字有兩個用途。第一，極數設錯，RPM 濾波器的中心頻率就整個偏掉，等於沒濾。第二，電氣頻率越高，下一節的鐵損越大，電調換相也要越快。我會把極數當成「低速扭力換高速損耗」的取捨：極數多，同樣的轉速下電氣頻率高。

Many multirotor motors are listed as 12N14P: 12 stator slots, 14 magnets. ArduPilot's ESC telemetry page says SERVO_BLH_POLES is generally the number of magnets in your motor, default 14, with small motors sometimes at 12, and it's used to convert the ESC's electrical RPM to true shaft RPM ([ArduPilot: ESC Telemetry](https://ardupilot.org/copter/docs/common-esc-telemetry.html)). Betaflight's RPM filtering guide says the same: ESCs report eRPM, the flight controller converts it with the pole count, and 14 is the default because typical 5-inch motors have 14 poles ([Betaflight: DShot RPM Filtering](https://betaflight.com/docs/wiki/guides/current/DSHOT-RPM-Filtering)).

The conversion: pole pairs = poles ÷ 2, eRPM = RPM × pole pairs, electrical frequency = eRPM ÷ 60. As a **demo calculation**, a 14-pole motor hovering at 6,000 rpm runs at 42,000 eRPM, or 700 Hz electrical. The prop's 1× from the last post is 100 Hz, but inside the motor that's 700 electrical cycles a second.

That number matters twice. Get the pole count wrong and the RPM filter's center frequency is off by a constant factor, which is the same as not filtering. And the higher the electrical frequency, the bigger the iron loss in the next section and the faster the ESC has to commutate. I treat pole count as a trade between low-speed torque and high-speed loss: more poles, higher electrical frequency at the same rpm.

---

## 4. 損失去哪了：銅損、鐵損、機械損｜Where the Losses Go: Copper, Iron, Mechanical

**銅損**就是線圈電阻發熱，i²R。它跟電流平方成正比，所以大負載時最兇。Drela 模型裡的 R 就是在算它。還有一個常被忽略的地方：銅的電阻會隨溫度上升。維基百科的電阻率表裡，退火銅的溫度係數是 3.93 × 10⁻³ /K（[Wikipedia：Electrical resistivity and conductivity](https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity)）。**示範計算**：線圈從 25 °C 熱到 85 °C，電阻大約變 1 + 0.00393 × 60 ≈ 1.24 倍，銅損也跟著多兩成多。

**鐵損**發生在定子鐵芯裡，分成磁滯損和渦流損。維基百科「Magnetic core」條目寫得很清楚：每個週期的磁滯能量損失固定，所以磁滯損跟頻率成正比；Legg 方程裡渦流項跟頻率平方成正比；鐵芯做成有絕緣塗層的薄矽鋼片，片越薄，渦流損越小（[Wikipedia：Magnetic core](https://en.wikipedia.org/wiki/Magnetic_core)）。這裡的頻率是上一節的電氣頻率，不是轉速。

**機械損**是軸承摩擦和風阻。Drela 模型把鐵損和機械損都塞進空載電流 i₀，假設它是常數。我會記得這是一個簡化：實際上 i₀ 會隨轉速上升，所以這個模型在高轉速區會把效率估得太樂觀。

把兩條式子合起來，Drela 給的效率是 η = (1 − i₀/i) × 1/(1 + iR·KV/Ω)。在固定電壓下對電流微分，效率最高點落在 i = √(i₀ · v / R)。這是**公式推導**，意思很直觀：電流太小，空載損耗占比大；電流太大，銅損占比大；最高點在兩者打平的地方。

**Copper loss** is winding resistance heating, i²R. It goes with current squared, so it dominates at high load, and it's what R in Drela's model captures. One thing people forget: copper resistance rises with temperature. Wikipedia's resistivity table lists annealed copper at a temperature coefficient of 3.93 × 10⁻³ /K ([Wikipedia: Electrical resistivity and conductivity](https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity)). As a **demo calculation**, heating the windings from 25 °C to 85 °C raises resistance by about 1 + 0.00393 × 60 ≈ 1.24×, and copper loss with it.

**Iron loss** happens in the stator core and has two parts. Wikipedia's "Magnetic core" entry explains that hysteresis loss per cycle is fixed, so hysteresis power rises proportionally with frequency; in Legg's equation the eddy-current term goes with frequency squared; and cores are built from thin insulated laminations because thinner sheets cut eddy loss ([Wikipedia: Magnetic core](https://en.wikipedia.org/wiki/Magnetic_core)). The frequency here is the electrical frequency from the previous section, not shaft rpm.

**Mechanical loss** is bearing friction and windage. Drela's model lumps iron and mechanical loss into the zero-load current i₀ and treats it as a constant. I keep in mind that this is a simplification: real i₀ rises with speed, so the model is optimistic at high rpm.

Combining the two equations, Drela's efficiency is η = (1 − i₀/i) × 1/(1 + iR·KV/Ω). At fixed voltage, differentiating with respect to current puts peak efficiency at i = √(i₀ · v / R). This is a **formula derivation**, and the intuition is simple: at low current the no-load loss dominates, at high current copper loss dominates, and the peak sits where they balance.

---

## 5. 效率圖怎麼讀｜How to Read an Efficiency Map

效率圖的橫軸是轉速、縱軸是扭力，上面畫等效率線。廠商給的效率圖是量出來的；下面這張是我用馬達 A 的參數、Drela 模型算的**示範圖，理論模型，非實測**，只是為了說明怎麼讀。

![無刷馬達效率圖示範：KV 900、R 0.060 Ω、i₀ 0.8 A，橫軸轉速、縱軸扭力，標出懸停點約 84% 與 2 倍推力點約 86%（示範計算，非實測）｜BLDC motor efficiency map demo: 900 KV, R 0.060 Ω, i₀ 0.8 A, speed vs torque with the hover point near 84% and the 2× thrust point near 86% (demo calculation, not measured)](__BASE__assets/images/drone/w50-efficiency-map.png)

我看效率圖會先找三件事：

- **高效率島在哪。** 示範圖裡的高效率區在中高轉速、中等扭力。真實馬達的島通常比模型小，因為鐵損會隨轉速往上爬。
- **懸停點落在哪。** 示範模型裡，馬達 A 的懸停點在 6,000 rpm、0.082 N·m，效率約 84%；2 倍推力點效率約 86%（同一個示範模型）。懸停點如果落在低扭力的邊緣，代表馬達偏大，多出來的是重量；落在高扭力、低效率的角落，代表馬達偏小，會熱。
- **圖是在什麼電壓、什麼溫度下量的。** 同一顆馬達，照上一節的示範計算，冷機和熱機的 R 差兩成多，效率圖會跟著移。圖上沒寫測試條件的，我會打折看。

多旋翼大部分時間在懸停或巡航，所以我會讓懸停點盡量靠近高效率區，再確認最大推力點不要掉進電壓不夠的區域。這兩個檢查我都會做完才下單。

An efficiency map plots speed on the x-axis and torque on the y-axis, with contours of constant efficiency. Manufacturer maps are measured. The one above is a **demo map from a theoretical model, not a measurement**: Motor A's parameters run through Drela's equations, just to show how to read one.

I look for three things:

- **Where the high-efficiency island is.** In the demo it sits at mid-to-high speed and moderate torque. Real motors usually have a smaller island, because iron loss climbs with speed.
- **Where hover lands.** In the demo model, Motor A hovers at 6,000 rpm and 0.082 N·m, about 84% efficient; the 2× thrust point is about 86% (same demo model). Hover on the low-torque edge means the motor is oversized and you're carrying extra weight. Hover in the high-torque, low-efficiency corner means it's undersized and will run hot.
- **What voltage and temperature the map was measured at.** Per the demo calculation above, cold and hot R differ by roughly a quarter, and the map shifts with it. If the test conditions aren't on the chart, I discount it.

A multirotor spends most of its time hovering or cruising, so I try to put hover close to the efficient region and then check that the max-thrust point doesn't fall where voltage runs out. I do both checks before buying anything.

---

## 6. 磁鐵：釹鐵硼的溫度等級和供應風險｜Magnets: NdFeB Temperature Grades and Supply Risk

外轉子無刷馬達的轉子上貼的是釹鐵硼磁鐵。等級名稱像 N52、N42SH：數字是磁能積，字尾是矯頑力等級。Apex Magnets 的等級表寫，一般 N 等級的最高工作溫度是 80 °C，M、H、SH、UH、EH 這些高溫等級從 M 的 100 °C 到 EH 的 200 °C（[Apex Magnets：Grade Chart](https://www.apexmagnets.com/n-grade-comparison)）。XAK 的等級說明則提到，高矯頑力靠加重稀土鏑或鋱，所以高溫等級比較貴（[XAK：Neodymium Grade Guide](https://xakmag.com/resources/neodymium-grade-guide.html)）。

這就接到供應鏈。IEA 2025 年 10 月的評論指出，磁鐵用稀土的分離精煉中國約占 91%，燒結永磁的產量中國占 94%（[IEA](https://www.iea.org/commentaries/with-new-export-controls-on-critical-minerals-supply-concentration-risks-become-reality)）。中國 2025 年 4 月 4 日起，對釤、釓、鋱、鏑、鎦、鈧、釔七種中重稀土實施出口許可，含鋱或鏑的釹鐵硼磁鐵也在管制清單裡（[商務部 海關總署公告 2025 年第 18 號](https://www.mofcom.gov.cn/zfxxgk/fdzdgknr/ztfl/dwmygl/art/2025/art_99cf6e4b536d4a6796e6e2ed6d79f12c.html)；[Strategic Raw Material 整理](https://strategicrawmaterial.com/blog/export-controls)）。2025 年 10 月加碼的那一包措施，商務部和海關總署 11 月 9 日公告，從 2026 年 11 月 11 日到 2027 年 1 月 10 日繼續暫停（[商務部公告 2026 年第 58 號](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)）。

對做無人機的人，我會這樣看：

- **熱設計可以換掉一部分供應風險。** 馬達散熱做得好、磁鐵溫度壓得低，就有機會用不含重稀土或含量少的等級。這是我的判斷，前提是要量磁鐵實際溫度，不是猜。
- **問供應商成分。** 同一個 N 等級可能含或不含鏑、鋱，管不管制差很多。BOM 上只寫「N52」是不夠的。
- **美國市場還多一層。** 本週美國公布的無人機「相關元件」清單把馬達列進去了（見下面新聞），馬達以後要能講清楚是誰製造、在哪組裝。

The rotor of an outrunner carries NdFeB magnets. Grades read like N52 or N42SH: the number is energy product, the suffix is the coercivity class. Apex Magnets' chart lists standard N grades at 80 °C max working temperature, with the M, H, SH, UH and EH high-temperature grades running from 100 °C for M to 200 °C for EH ([Apex Magnets: Grade Chart](https://www.apexmagnets.com/n-grade-comparison)). XAK's grade guide explains that the higher coercivity comes from heavy rare earths, dysprosium or terbium, which is why high-temperature grades cost more ([XAK: Neodymium Grade Guide](https://xakmag.com/resources/neodymium-grade-guide.html)).

That's where the supply chain comes in. An IEA commentary from October 2025 puts China at about 91% of separation and refining for magnet rare earths and 94% of sintered permanent magnet production ([IEA](https://www.iea.org/commentaries/with-new-export-controls-on-critical-minerals-supply-concentration-risks-become-reality)). Since April 4, 2025, China has required export licenses for seven medium and heavy rare earths (samarium, gadolinium, terbium, dysprosium, lutetium, scandium, yttrium), including NdFeB magnets containing terbium or dysprosium ([MOFCOM/Customs Announcement No. 18 of 2025](https://www.mofcom.gov.cn/zfxxgk/fdzdgknr/ztfl/dwmygl/art/2025/art_99cf6e4b536d4a6796e6e2ed6d79f12c.html); [Strategic Raw Material](https://strategicrawmaterial.com/blog/export-controls)). The broader October 2025 package stays suspended from November 11, 2026 to January 10, 2027 under a November 9 notice from MOFCOM and Customs ([MOFCOM Announcement No. 58 of 2026](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)).

For drone builders, here's how I see it:

- **Thermal design can buy down supply risk.** Keep the magnets cooler and you may be able to use grades with little or no heavy rare earth. That's my judgment, and it depends on measuring the actual magnet temperature rather than guessing.
- **Ask suppliers for composition.** The same N grade may or may not contain Dy or Tb, and that decides whether it's controlled. "N52" on a BOM isn't enough.
- **The US market adds another layer.** This week's US list of "associated elements" for drones includes motors (see the news below), so you'll need to say who made a motor and where it was assembled.

---

## 7. 挑馬達前的檢查清單｜Checklist Before You Pick a Motor

1. **先有槳和懸停扭力。** 從槳的推力和 FM 算出懸停軸功率和扭力，沒有這個數，看效率圖沒意義。
2. **用電池電壓配 KV。** 確認最大推力點需要的電壓在電池放電末段還夠用，不是只看滿電。
3. **比 Km，不是比 KV。** 同尺寸的馬達，Km 大的在同樣扭力下銅損少。規格表沒有 Km，就用 Kt 和 R 自己算 Kt/√R。
4. **極數要寫進飛控。** RPM 濾波和遙測都靠它。
5. **看效率圖的測試條件。** 電壓、溫度、用什麼槳量的，沒寫就打折。
6. **磁鐵等級和成分。** 問清楚工作溫度等級和是否含鏑、鋱，對出口市場的文件要求先做準備。

1. **Start with the prop and hover torque.** Without hover shaft power and torque from thrust and FM, the efficiency map means nothing.
2. **Match KV to battery voltage.** Check the max-thrust point still has enough voltage near the end of discharge, not just on a full pack.
3. **Compare Km, not KV.** Among same-size motors, higher Km means less copper loss at the same torque. If the datasheet lacks Km, compute Kt/√R yourself.
4. **Put pole count into the flight controller.** RPM filtering and telemetry depend on it.
5. **Check the map's test conditions.** Voltage, temperature and which prop; if they're missing, discount it.
6. **Magnet grade and composition.** Ask for the temperature class and whether it contains Dy or Tb, and prepare the paperwork export markets will ask for.

---

## 工程師重點｜Engineer's Takeaways

1. **KV 配電壓，Km 定效率。** 同一顆定子換繞線，懸停效率幾乎不變；KV 太低是電壓不夠，不是沒扭力。
   **KV matches voltage; Km sets efficiency.** Rewinding the same stator barely changes hover efficiency; too-low KV runs out of voltage, not torque.
2. **鐵損看電氣頻率。** 14 極馬達的電氣頻率是轉速的 7 倍，鐵損和電調換相都跟著它走。
   **Iron loss follows electrical frequency.** A 14-pole motor's electrical frequency is 7× shaft speed; iron loss and commutation follow it.
3. **磁鐵溫度是供應鏈問題。** 散熱好，就可能少用含鏑、鋱的高溫等級。
   **Magnet temperature is a supply-chain issue.** Better cooling can mean fewer Dy/Tb high-temperature grades.

---

## 下週預告｜Next Week

下一篇我想接著談推力台：這篇的效率圖是算的，下一篇要講怎麼把它量出來，而且量得可信。｜Next I want to get into thrust stands: this post's efficiency map was computed, and the next one is about measuring it in a way you can trust.

---

## 本週無人機大新聞｜This Week's Big Drone News

### 1. 工研院：台灣無人機整機出口首度破百億｜ITRI: Taiwan's Drone Exports Top NT$10 Billion for the First Time

工研院 12/8 的產業景氣展望記者會說，台灣無人機整機出口 2026 年 1 到 10 月累計 102.1 億元，首度突破百億；初估 2026 年無人機產值 221.9 億元，預估 2027 年 303.8 億元。出口市場以捷克近六成居首，波蘭第二，沙烏地阿拉伯第三，但沙烏地的出口單價約為捷克、波蘭的 10 倍（[工研院](https://www.itri.org.tw/ListStyle.aspx?DisplayStyle=01_content&MGID=115120812415533072&MmmID=1036276263153520257&SiteID=1)）。

出口集中在兩個歐洲國家，沙烏地的單價卻高十倍。我的判斷是，台灣現在賣得動的多半是單價不高的機型，要往高單價走，動力、導航這些次系統得自己做得出來。

ITRI said at a December 8 outlook briefing that Taiwan's complete-drone exports reached NT$10.21 billion for January to October 2026, topping NT$10 billion for the first time; it puts 2026 drone output at about NT$22.19 billion and forecasts NT$30.38 billion for 2027. The Czech Republic took nearly 60% of exports, Poland was second and Saudi Arabia third, with Saudi unit prices about 10 times those for the Czech Republic and Poland ([ITRI](https://www.itri.org.tw/ListStyle.aspx?DisplayStyle=01_content&MGID=115120812415533072&MmmID=1036276263153520257&SiteID=1)).

Exports lean on two European buyers, while Saudi unit prices are ten times higher. My judgment is that Taiwan mostly sells lower-priced airframes today, and moving up depends on making subsystems like propulsion and navigation locally.

### 2. 美國公布無人機「相關元件」清單：馬達、電調都在內｜US Lists Drone "Associated Elements," Including Motors and ESCs

美國聯邦採購安全委員會 12/8 在聯邦公報刊登臨時規則，訂出《2023 年美國安全無人機法》所說的「相關元件」，共 10 類：飛控或機載電腦、通訊系統、地面站、停靠站、網路管理軟體、任務規劃軟體、電池、電池管理系統、馬達、電調。聯邦機構和拿聯邦經費的單位，不能採購或操作特定外國實體製造或組裝的這些元件。規則 2027 年 1 月 7 日生效，意見也收到同一天（[Federal Register](https://www.federalregister.gov/documents/2026/12/08/2026-24845/american-security-drone-act-of-2023-unmanned-aircraft-system-uas-list-of-associated-elements)）。

同一週，英國 ePropelled 發表在英國設計、製造和組裝的新電調系列：先推 40A，60A、100A 原文說 12 月內陸續推出；另有每路 20A 的四合一版本，支援 DShot 和 DroneCAN（[ePropelled](https://epropelled.com/blogs/press-releases/epropelled-expands-uav-electronics-portfolio-with-new-motor-controllers-and-4-in-1-esc)）。

清單把馬達和電調寫進去，對這篇的主題很直接。以前「非紅」大多講飛控和圖傳，現在動力系統也要能追溯。我會預期馬達廠被問到的第一個問題，就是上面那節講的磁鐵從哪來。

The Federal Acquisition Security Council published an interim rule on December 8 listing the "associated elements" covered by the American Security Drone Act of 2023. There are 10: flight controller or onboard computer, communications, ground control station, docking station, network management software, mission planning software, battery, battery management system, motors, and electronic speed controllers. Federal agencies and federal funding recipients can't buy or operate these if made or assembled by certain foreign entities. The rule takes effect January 7, 2027, which is also the comment deadline ([Federal Register](https://www.federalregister.gov/documents/2026/12/08/2026-24845/american-security-drone-act-of-2023-unmanned-aircraft-system-uas-list-of-associated-elements)).

The same week, the UK's ePropelled launched a new ESC line designed, made and assembled in Britain: the 40A comes first, with the 60A and 100A following through December, according to the release, plus a 4-in-1 rated at 20A per motor, supporting DShot and DroneCAN ([ePropelled](https://epropelled.com/blogs/press-releases/epropelled-expands-uav-electronics-portfolio-with-new-motor-controllers-and-4-in-1-esc)).

Motors and ESCs on the list hits this post's topic directly. "Non-red" used to mean flight controllers and video links; now propulsion has to be traceable too. I expect the first question motor makers get is where the magnets come from.

### 3. 首批 MQ-9B 接裝，國產騰雲二型補低空｜First MQ-9Bs Enter Service, Domestic Teng Yun II to Cover Lower Altitudes

空軍 12/8 在花蓮基地辦首批 2 架 MQ-9B 接裝典禮，由空軍司令主持，AIT 等單位出席；空軍說後續會依計畫推動專業訓練、建立維修能量和擴大系統整合（[軍聞社](https://mna.mnd.gov.tw/news/detail/?UserKey=216c4415-3e26-44b9-bc16-55133a9f9db0)）。台北時報 12/11 引述消息人士，軍方高層已核定製造 5 架國產騰雲二型，跟 MQ-9B 組成高低搭配，MQ-9B 管高空、騰雲二型管中低空；全案 MQ-9B 4 架，另 2 架明年交付。消息人士也說，MQ-9B 單價高、大型無人機容易被防空武器威脅，是擱置增購的原因之一（[Taipei Times](https://www.taipeitimes.com/News/taiwan/archives/2026/12/11/2003869277)）。

我比較在意的是「擱置增購」這句。高價平台買少量、國產平台補數量，這個方向如果確定，國內的長航時中型無人機就有比較穩定的需求。

The Air Force held an induction ceremony for its first two MQ-9Bs at Hualien on December 8, led by the Air Force commander with AIT in attendance, and said training, maintenance capacity and system integration will follow ([MNA](https://mna.mnd.gov.tw/news/detail/?UserKey=216c4415-3e26-44b9-bc16-55133a9f9db0)). The Taipei Times reported on December 11, citing a source, that top officials approved building five domestic Teng Yun II drones for a "high-low" mix, with MQ-9B up high and Teng Yun II at lower altitudes; the MQ-9B order is four aircraft, with two more due next year. The source said the MQ-9B's high unit price and vulnerability to air defenses are among the reasons further purchases were shelved ([Taipei Times](https://www.taipeitimes.com/News/taiwan/archives/2026/12/11/2003869277)).

The part I care about is "shelved further purchases." If the direction is a few expensive platforms plus domestic ones for numbers, Taiwan's medium long-endurance drones get steadier demand.

### 4. 漢翔法說會：黑翼X、V-BAT、視覺導航｜AIDC Investor Call: Black Wing X, V-BAT, Visual Navigation

漢翔 12/9 法說會說明無人機布局：跟成功大學合作的「黑翼X」10 月亮相，串聯十多家國內業者；跟 Shield AI 合作的 V-BAT 拿下海巡署艦載無人機標案，已交機試飛；跟美商 Vantor 合作的 AIxVNAV 視覺導航定位系統，用來克服 GNSS 干擾；無人機反制系統已支援台北港關務運輸和矯正署的演習（[中央社](https://www.cna.com.tw/news/afe/202612090279.aspx)）。

我會優先追視覺導航這一項。GNSS 一被干擾，靠衛星定位的機隊就得換方法，國內能做出可用的視覺定位，我認為比多一個機型更有價值。我想看的是它在海面這種紋理少的場景表現怎樣。

AIDC laid out its drone work at a December 9 investor call: the Black Wing X, developed with National Cheng Kung University, debuted in October and links more than ten local suppliers; its V-BAT partnership with Shield AI won the Coast Guard's shipborne drone tender and aircraft are already delivered and flying; AIxVNAV, a visual navigation system built with US firm Vantor, targets GNSS jamming; and its counter-drone system has supported Taipei Port customs and a corrections-agency drill ([CNA](https://www.cna.com.tw/news/afe/202612090279.aspx)).

Visual navigation is the one I'd follow. Once GNSS is jammed, a fleet that relies on satellites needs another way to fix position, and I think a usable domestic visual system is worth more than another airframe. What I want to know is how it performs over open water, where there's little texture to track.

### 5. 珠海航展：主打量產和低成本｜Zhuhai Airshow: Mass Production and Low Cost

路透 12/10 報導珠海航展，中國國營廠商主打可量產、蜂群和網路化作戰的無人機。報導引環球時報說，AVIC 要用汽車製造技術擴產 CS-200 和 CS-500 兩款高速無人機，產線設計年產 1 萬架，最高可到 10 萬架；CS-200 酬載 50 公斤。路透也提醒，部分系統仍是原型（[Reuters 經 CNN 轉載](https://www.cnn.com/2026/12/10/china/airshow-drones-tech-intl-hnk)）。中新網報導，重明科技在航展發表 CM100 貨運無人機，最大商載 10 噸、設計航程 2,500 公里（[中新網](https://www.chinanews.com.cn/gn/2026/12-07/10744565.shtml)）。

年產 1 萬架是設計值，還沒有實績。「用汽車產線做無人機」這個說法，跟[上一篇](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)新聞裡美國廠商講的量產能力是同一個方向。我的判斷是，台灣的出口數字在長，但接下來要比的是產線。

Reuters reported from Zhuhai on December 10 that Chinese state-linked makers were pitching drones built for mass production, swarming and networked warfare. Citing the Global Times, it said AVIC plans to use car-manufacturing techniques to ramp up the CS-200 and CS-500 high-speed drones, with lines designed for 10,000 units a year and up to 100,000; the CS-200 carries 50 kg. Reuters also noted some systems are still prototypes ([Reuters via CNN](https://www.cnn.com/2026/12/10/china/airshow-drones-tech-intl-hnk)). China News Service reported the CM100 cargo drone from AVIC-backed Chongming, with a 10-tonne max payload and 2,500 km design range ([China News](https://www.chinanews.com.cn/gn/2026/12-07/10744565.shtml)).

Ten thousand a year is a design figure with no track record yet. "Build drones on car lines" points the same way as the US maker's comments on scale in [the last post](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html). My judgment: Taiwan's exports are growing, but the next contest is production lines.

### 本週短訊｜Briefs

- DoorDash 和 Wing 12/7 宣布 2027 年新增休士頓、辛辛那提、底特律、堪薩斯城、奧蘭多、鳳凰城、費城 7 個都會區的無人機外送（[Axios](https://www.axios.com/2026/12/07/doordash-drone-delivery-houston-cincinnati-detroit-kansas-city-orlando-phoenix-and-philadelphia)）。｜DoorDash and Wing will add drone delivery in seven more US metros in 2027.
- AeroVironment 12/8 公布截至 10/31 的季度營收 5.495 億美元、年增 16%，單季新訂單 12 億美元（[AeroVironment](https://www.avinc.com/2026/12/08/aerovironment-announces-fiscal-2027-second-quarter-results/)）。｜AeroVironment reported $549.5M quarterly revenue, up 16%, with $1.2B in new orders.
- Auterion 12/10 完成 1.5 億美元 C 輪募資，由 Valor Equity Partners 領投（[DroneDJ](https://dronedj.com/2026/12/10/auterion-funding-series-c-drone/)）。｜Auterion closed a $150M Series C led by Valor Equity Partners.
- Swarm Aero 12/8 拿到美國海軍合約，部署 Legion 指揮控制軟體，第一年 4,060 萬美元（[Yahoo Finance](https://finance.yahoo.com/technology/articles/swarm-aero-awarded-40-million-130000449.html)）。｜Swarm Aero won a US Navy contract for its Legion C2 software, $40.6M in year one.
- 挪威 Nordic Unmanned 12/11 和歐洲海事安全局簽下最高 800 萬歐元、最長 4 年的框架合約，用無人機量測船舶排放（[DroneXL](https://dronexl.co/2026/12/11/nordic-unmanned-emsa-8m-ship-emissions-drone-contract/)）。｜Nordic Unmanned signed an EMSA framework deal worth up to €8M for ship-emissions drone flights.

---

## 下週可能發展｜What to Watch Next Week

- **12/14、12/15 工研院和 DEKRA 無人機國際驗證論壇。** 北部、中南部各一場，會分享巴塞隆納的監管沙盒（[工商時報](https://www.ctee.com.tw/news/20261207701845-431202)）。｜**Dec 14–15:** ITRI and DEKRA hold drone certification forums in northern and central-southern Taiwan.
- **12/15 海軍 280 架垂直起降無人機開標。** 預算 359.7 億元，須 3 家以上合格廠商投標才能開標（[自由時報轉載](https://meid.nat.gov.tw/casid/NewsView01.aspx?NID=CBFF10BDD796483B18646E80444D0E2CFEB2D861226FD806BC760F873E12CFD027051FC1EDA24AED)）。｜**Dec 15:** bids open for the Navy's 280 VTOL drones; at least three qualified bidders are required.
- **FAA Part 108 還在白宮審查。** 12/7 法定期限已過，最終規則還沒刊登（[Unmanned Airspace](https://www.unmannedairspace.info/uncategorized/faa-misses-part-108-bvlos-deadline/)）。｜**Part 108:** the December 7 deadline passed with the BVLOS rule still under White House review.
- **再往後看：1/7 和 1/10。** 美國相關元件規則 1/7 生效；中國那包稀土措施的暫停到 1/10（[Federal Register](https://www.federalregister.gov/documents/2026/12/08/2026-24845/american-security-drone-act-of-2023-unmanned-aircraft-system-uas-list-of-associated-elements)、[商務部](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)）。｜**Further out:** the US associated-elements rule takes effect Jan 7; China's rare-earth suspension runs to Jan 10.

---

**ChaoWei｜無人機工程師｜Drone Engineer**

履歷｜Resume：[cwliao.com](https://cwliao.com)

連載頁｜Series：[無人機開發 52 週｜Drone Dev in 52 Weeks](__BASE__series/drone/index.html)
