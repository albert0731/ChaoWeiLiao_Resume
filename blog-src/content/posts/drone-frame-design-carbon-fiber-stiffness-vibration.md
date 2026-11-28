---
title: "無人機機架設計：碳纖維、剛性與振動，共振頻率怎麼抓"
titleEn: "Drone Frame Design: Carbon Fiber Frames, Stiffness and Vibration"
date: "2026-11-28"
slug: drone-frame-design-carbon-fiber-stiffness-vibration
series: drone
draft: true
tags: ["無人機開發 52 週", "無人機機架", "碳纖維", "振動", "非紅供應鏈", "carbon fiber frame"]
excerpt: "無人機機架怎麼選材、抓剛性和共振頻率？用碳纖維與鋁的官方數據、懸臂樑估算和飛控日誌確認振動，再談碳纖維非紅來源。附本週無人機新聞。"
excerptEn: "Drone frame design: carbon fiber frame vs aluminum data, estimating arm resonance, checking vibration in flight logs, and non-red carbon fiber sourcing."
coverImage: "__BASE__assets/images/drone/w48-materials.png"
---

**摘要：** 機架常被當成「買現成的就好」的零件，但飛控看到的振動，很大一部分是機架決定的。這篇從碳纖維和鋁的官方數據講起，用懸臂樑公式估一支機臂的共振頻率，再講怎麼用 PX4、ArduPilot、Betaflight 的日誌確認，最後談碳纖維的非紅來源要怎麼問。後半是本週無人機新聞與下週看點。

**Summary:** The frame is often treated as an off-the-shelf part, yet much of the vibration your flight controller sees is decided by it. This post starts from official carbon fiber and aluminum data, estimates an arm's resonance with a cantilever formula, shows how to confirm it in PX4, ArduPilot and Betaflight logs, and ends with how to ask about non-red carbon fiber sourcing. The second half covers this week's drone news and what to watch next.

---

## 開場：機架是飛控的一部分｜Opening: The Frame Is Part of the Flight Controller

[上一篇講飛控韌體](__BASE__2026/11/px4-ardupilot-betaflight-open-source-flight-firmware.html)時提到，ArduPilot Copter 4.7.3 修了一個振動失效保護的問題。那個功能存在的理由很直接：振動太大，加速度計的資料就不可信，位置估測跟著壞掉。

ArduPilot 的文件講得更白：多旋翼最大的振動來源通常是槳葉掃過機臂，而機架、特別是機臂的撓曲，是不同步振動的一大原因，所以機臂越硬越好（[ArduPilot：Vibration Damping](https://ardupilot.org/copter/docs/common-vibration-damping.html)）。PX4 的濾波文件也寫，軟的機架或軟的避震座會增加控制延遲，因為它們本身就像一個濾波器（[PX4：Filter Tuning](https://docs.px4.io/main/en/config_mc/filter_tuning.html)）。

所以我會把無人機機架當成飛控迴路的一部分，不是一塊拿來鎖東西的板子。[〈推重比怎麼抓〉](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html)算的是機架要扛多重，這篇算的是它會怎麼抖。

這週新聞裡也有一條線跟機架有關：美國國防部在找車廠幫忙供應無人機零件，台灣的國造無人機委製、商購案也重新開出來（見後面新聞）。量產一開始，機架用什麼纖維、在哪裡做，就變成採購文件上的問題。

In [the last post on flight firmware](__BASE__2026/11/px4-ardupilot-betaflight-open-source-flight-firmware.html) I mentioned that ArduPilot Copter 4.7.3 fixed a vibration failsafe issue. That feature exists for a simple reason: when vibration is too high, accelerometer data stops being trustworthy, and the position estimate goes with it.

ArduPilot's docs are blunt about the cause: on copters the largest vibration source is normally the blades passing over the arms, and frame flex, especially arm flex, is a big cause of asynchronous vibration, so arms should be as rigid as possible ([ArduPilot: Vibration Damping](https://ardupilot.org/copter/docs/common-vibration-damping.html)). PX4's filter guide adds that a soft airframe or soft vibration mount increases control latency, because they act as a filter ([PX4: Filter Tuning](https://docs.px4.io/main/en/config_mc/filter_tuning.html)).

So I treat the frame as part of the control loop, not a plate to bolt things onto. [The thrust-to-weight post](__BASE__2026/11/drone-thrust-to-weight-ratio-weight-budget.html) worked out how much the frame has to carry; this one is about how it shakes.

There's a frame angle in this week's news too: the Pentagon is talking to automakers about supplying drone parts, and Taiwan's contracted and commercial drone purchases are moving again (see the news below). Once production starts, what fiber your frame uses and where it was made become procurement questions.

---

## 1. 碳纖維的數字，要看是哪一層的數字｜Carbon Fiber Numbers: Know Which Layer You're Reading

賣機架的人最愛講「碳纖維比鋼強、比鋁輕」。這句話不算錯，但數字常常拿錯層級。拿 Toray T700S 這款很常見的標準模數碳纖維當例子（[Toray T700S 規格表](https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf)）：

| 項目｜Property | T700S 纖維本身｜Fiber | T700S 單向複材，0°｜UD laminate, 0° | T700S 單向複材，90°｜UD laminate, 90° | 6061 鋁合金｜6061 aluminum |
|---|---|---|---|---|
| 拉伸模數｜Tensile modulus | 230 GPa | 134 GPa | — | 約 68–69 GPa |
| 拉伸強度｜Tensile strength | 4,900 MPa | 2,860 MPa | 81 MPa | 依熱處理而定 |
| 密度｜Density | 1.80 g/cm³ | — | — | 2.70 g/cm³ |
| 電阻率｜Resistivity | 1.6×10⁻³ Ω·cm | — | — | 約 3.3–3.9×10⁻⁶ Ω·cm |

複材數字是 Toray 以 60% 纖維體積比、環氧樹脂 130 °C 固化做的標準化值；鋁的數字來自 [6061 鋁合金條目](https://en.wikipedia.org/wiki/6061_aluminium_alloy)。

看這張表我會注意三件事：

**第一，纖維的 230 GPa 不是你機架的數字。** 纖維泡進樹脂做成單向板，順纖維方向剩 134 GPa。市面上的機架板大多是織布或多方向疊層，要兼顧各方向，順某一個方向的模數只會更低。所以買板材時，我會建議直接問廠商：疊層是什麼、板子的模數有沒有實測。

**第二，碳纖維非常「有方向性」。** 同一塊單向板，順纖維拉伸強度 2,860 MPa，垂直纖維只剩 81 MPa，差了三十幾倍。這解釋了很多摔機現場：機臂沿著纖維方向裂開、鎖孔邊緣分層。開孔、鎖點、機臂根部的夾持，都是要特別設計的地方。

**第三，碳纖維會導電。** T700S 的電阻率大約是鋁的 400 到 500 倍，但它還是導體。ExpressLRS 的文件提醒，把接收機的陶瓷天線塞在碳板後面會降低效能，碳纖維也可能擋住其中一支天線（[ExpressLRS：Hardware Selection](https://www.expresslrs.org/hardware/hardware-selection/)）。天線要伸出機架外，電線經過碳板切邊的地方要包好，這兩件事我會在組裝檢查表上寫出來。

![無人機機架材料對照，碳纖維與鋁：纖維 230 GPa、單向複材順纖維 134 GPa、垂直纖維拉伸強度只有 81 MPa，6061 鋁約 69 GPa（資料來源：Toray T700S 規格表）｜Carbon fiber frame materials vs aluminum: fiber 230 GPa, UD laminate 134 GPa along the fiber, only 81 MPa tensile strength across it, 6061 aluminum about 69 GPa (source: Toray T700S data sheet)](__BASE__assets/images/drone/w48-materials.png)

Frame sellers love "carbon fiber is stronger than steel and lighter than aluminum." Not wrong, but the numbers usually come from the wrong layer. Take Toray T700S, a very common standard-modulus fiber ([Toray T700S data sheet](https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf)): the fiber itself is 230 GPa and 4,900 MPa at 1.80 g/cm³. As a unidirectional laminate (normalized to 60% fiber volume, epoxy cured at 130 °C), it's 134 GPa and 2,860 MPa along the fiber, but only 81 MPa tensile strength across it. 6061 aluminum is about 68–69 GPa at 2.70 g/cm³ ([6061 aluminium alloy](https://en.wikipedia.org/wiki/6061_aluminium_alloy)).

Three things I take from that table:

**The fiber's 230 GPa is not your frame's number.** In a UD laminate it drops to 134 GPa along the fiber, and most frame plates are woven or multi-directional layups, so the modulus in any one direction is lower still. So when buying plate, ask the supplier directly: what's the layup, and has the plate modulus been measured?

**Carbon fiber is strongly directional.** The same UD laminate goes from 2,860 MPa along the fiber to 81 MPa across it, a factor of more than thirty. That explains a lot of crash damage: arms splitting along the fiber, delamination around bolt holes. Holes, fastening points and arm-root clamps need real design attention.

**Carbon fiber conducts.** T700S's resistivity is roughly 400–500 times aluminum's, but it's still a conductor. ExpressLRS warns that a ceramic receiver antenna tucked deep in a stack behind carbon loses performance, and that carbon can block one antenna ([ExpressLRS: Hardware Selection](https://www.expresslrs.org/hardware/hardware-selection/)). Antennas go outside the frame, and wires crossing cut carbon edges get protected. Both are on my assembly checklist.

---

## 2. 一支機臂的共振頻率，可以先用手算｜Estimating an Arm's Resonance by Hand

有限元素分析當然最準，但在選料階段，我會先用最簡單的模型抓量級：把機臂當成一端固定的懸臂樑，馬達加槳當成末端的集中質量。

懸臂樑末端受力的撓度是 δ = FL³/(3EI)，所以末端剛性 k = 3EI/L³（[Deflection (engineering)](https://en.wikipedia.org/wiki/Deflection_(engineering))）。把管子本身質量的 33/140 加到末端質量上（Rayleigh 法的常見近似），第一階彎曲頻率約為 f ≈ (1/2π)·√(k / (M + 0.24·m管))（[Amrita 虛擬實驗室：末端集中質量懸臂樑](https://vlab.amrita.edu/?brch=175&cnt=1&sim=1078&sub=62)）。

下面是一組**示範用假設值，不是實測**：機臂長 250 mm，末端馬達加槳 100 g；鋁用 E = 69 GPa、2.70 g/cm³；碳纖維直接用上表單向複材 0° 的 134 GPa 當上限，密度用纖維 1.80、樹脂假設 1.2 g/cm³、纖維體積比 60% 算成約 1.56 g/cm³。

| 圓管（外徑／內徑）｜Tube (OD/ID) | 鋁：管重、頻率｜Al: mass, freq | 碳纖維（上限）：管重、頻率｜CF (upper bound): mass, freq |
|---|---|---|
| 16/14 mm | 31.8 g，約 64 Hz | 18.4 g，約 91 Hz |
| 20/18 mm | 40.3 g，約 91 Hz | 23.3 g，約 129 Hz |
| 20/17 mm | 58.8 g，約 105 Hz | 34.0 g，約 150 Hz |

再假設懸停轉速 6,000 rpm，馬達一倍頻就是 100 Hz，雙葉槳的槳葉通過頻率是 200 Hz。

這張表我想說的是：

- **幾何比材料重要。** 同樣是鋁，外徑從 16 加到 20 mm、壁厚從 1 加到 1.5 mm，頻率從 64 跳到 105 Hz。截面慣性矩 I 對管徑非常敏感，換材料只是 √E 的關係。
- **末端質量是大頭。** 100 g 的馬達加槳比管子重很多，換更大更重的馬達，頻率就往下掉。動力系統一改，機架要回頭再算一次。
- **轉速是一個區間，不是一條線。** 從懸停到滿油門，一倍頻和槳葉通過頻率會掃過一大段。完全避開不太可能，實際目標是：知道共振在哪裡，別讓它剛好落在懸停轉速上。
- **真實機臂會更低。** 實際碳管多半有 ±45° 層，模數比 134 GPa 低；機臂根部的夾具也不是真的「完全固定」。手算只是起點，最後要靠錘擊測試或飛行日誌。

![機臂第一階彎曲頻率示範計算：三種圓管尺寸下，鋁與碳纖維（上限）的頻率，對照假設懸停轉速 6,000 rpm 的一倍頻 100 Hz 和槳葉通過頻率 200 Hz（示範用假設值，非實測）｜Demo calculation of first arm bending frequency for three tube sizes, aluminum vs carbon fiber (upper bound), against 100 Hz (1×) and 200 Hz (blade pass) at an assumed 6,000 rpm hover (assumed values, not measured)](__BASE__assets/images/drone/w48-arm-frequency.png)

FEA is the accurate answer, but when choosing materials I first get the order of magnitude with the simplest model: the arm as a cantilever fixed at the hub, with motor and prop as a tip mass.

A tip-loaded cantilever deflects δ = FL³/(3EI), so tip stiffness is k = 3EI/L³ ([Deflection (engineering)](https://en.wikipedia.org/wiki/Deflection_(engineering))). Adding 33/140 of the tube's own mass to the tip mass (a common Rayleigh approximation), the first bending frequency is roughly f ≈ (1/2π)·√(k / (M + 0.24·m_tube)) ([Amrita Virtual Lab: cantilever with tip mass](https://vlab.amrita.edu/?brch=175&cnt=1&sim=1078&sub=62)).

The table above uses **assumed values for illustration, not measurements**: 250 mm arm, 100 g motor plus prop at the tip; aluminum at 69 GPa and 2.70 g/cm³; carbon fiber at the UD 0° value of 134 GPa as an upper bound, with density about 1.56 g/cm³ (fiber 1.80, resin assumed 1.2, 60% fiber volume). With an assumed 6,000 rpm hover, the motor's 1× frequency is 100 Hz and the two-blade pass frequency is 200 Hz.

What the table says:

- **Geometry beats material.** Same aluminum, going from 16 to 20 mm OD and 1 to 1.5 mm wall moves the frequency from 64 to 105 Hz. The area moment of inertia is very sensitive to diameter; material only enters as √E.
- **The tip mass dominates.** 100 g of motor and prop outweighs the tube. Heavier motors pull the frequency down, so whenever the power system changes, rerun the frame numbers.
- **RPM is a band, not a line.** From hover to full throttle, 1× and blade-pass sweep a wide range. You probably can't avoid crossing the resonance; the goal is to know where it is and keep it off hover RPM.
- **Real arms come in lower.** Real carbon tubes usually include ±45° plies, so their modulus is below 134 GPa, and the arm-root clamp is never perfectly rigid. Hand math is a starting point; a tap test or flight logs are the final word.

---

## 3. 用日誌確認，不要只靠濾波｜Confirm with Logs, Don't Lean on Filters

三套飛控都有看振動的工具，標準也寫得很清楚。

**ArduPilot：** VIBE 訊息的 VibeX/Y/Z 是主加速度計輸出的標準差，低於 30 m/s/s 通常可以接受，超過 60 m/s/s 幾乎一定會影響定位或定高；Clip 計數是加速度計打到 16G 上限的次數，理想是整趟都是 0。文件還給了軸向的線索：X 和 Y 都高，多半是馬達軸承或槳平衡；只有 X 或 Y 高，可能是飛控安裝有問題；Z 高，可能是槳葉彎了或馬達有上下間隙（[ArduPilot：Measuring Vibration](https://ardupilot.org/copter/docs/common-measuring-vibration.html)）。

**PX4：** 開高速率日誌（`SDLOG_PROFILE`），Flight Review 會畫出控制量的 FFT。濾波文件裡的靜態陷波濾波器 `IMU_GYRO_NF0_FRQ`／`IMU_GYRO_NF1_FRQ`，舉的例子就是「機架的彎曲模態」；動態陷波則用 ESC 回傳轉速或機上 FFT 追馬達頻率。文件同時寫了兩句我很認同的話：不要用濾波去修振動很大的機子，要修硬體；能從源頭減振，就不要靠軟體濾掉（[PX4：Filter Tuning](https://docs.px4.io/main/en/config_mc/filter_tuning.html)、[PX4：Vibration Isolation](https://docs.px4.io/main/en/assembly/vibration_isolation.html)）。

濾波的代價也有數字：PX4 文件列出陀螺儀低通 `IMU_GYRO_CUTOFF` 設 30 Hz 約延遲 8 ms，60 Hz 約 3.8 ms，120 Hz 約 1.9 ms。機架越抖，截止頻率就得壓越低，延遲就越大。

**Betaflight：** RPM 濾波用雙向 DShot 回傳的轉速，預設在 roll、pitch、yaw 各放 12 個陷波，蓋住每顆馬達前三個諧波；但文件明講，機架或槳的共振（頻譜上固定頻率的粗線）RPM 濾波拿不掉，要靠動態陷波（[Betaflight：DShot RPM Filtering](https://betaflight.com/docs/wiki/guides/current/DSHOT-RPM-Filtering)）。4.3 的調參筆記更直接：如果共振在整個油門範圍都固定在同一個頻率，手動加一個靜態陷波，效果會比動態陷波好（[Betaflight 4.3 Tuning Notes](https://betaflight.com/docs/wiki/tuning/4-3-Tuning-Notes)）。

所以第 2 節手算出來的那個頻率，在日誌裡應該是一條「不跟油門走」的線。對得上，代表模型大致對；對不上，先檢查機臂夾具和螺絲。

All three flight stacks have vibration tools, and their thresholds are written down.

**ArduPilot:** VibeX/Y/Z in the VIBE message are the standard deviation of the primary accelerometer. Below 30 m/s/s is normally acceptable; above 60 m/s/s nearly always causes position or altitude-hold problems. Clip counts increment each time an accelerometer hits its 16G limit and should ideally stay at zero. The docs also give axis hints: X and Y both high suggests motor bearings or prop balance; only X or Y high suggests the FC mounting; Z high suggests a bent blade or vertical play in a motor ([ArduPilot: Measuring Vibration](https://ardupilot.org/copter/docs/common-measuring-vibration.html)).

**PX4:** With the high-rate logging profile (`SDLOG_PROFILE`), Flight Review plots an FFT of the actuator controls. The static notch filters `IMU_GYRO_NF0_FRQ`/`IMU_GYRO_NF1_FRQ` are described with the example of "a bending mode of the airframe"; dynamic notches track motor frequencies from ESC RPM or onboard FFT. The docs also say two things I agree with: don't try to fix a high-vibration vehicle with filter tuning, fix the hardware; and reducing the source beats filtering it out ([PX4: Filter Tuning](https://docs.px4.io/main/en/config_mc/filter_tuning.html), [PX4: Vibration Isolation](https://docs.px4.io/main/en/assembly/vibration_isolation.html)). The cost is listed too: an `IMU_GYRO_CUTOFF` of 30 Hz adds about 8 ms of delay, 60 Hz about 3.8 ms, 120 Hz about 1.9 ms. The more the frame shakes, the lower the cutoff, the more latency.

**Betaflight:** The RPM filter uses bidirectional DShot telemetry and by default runs 12 notches each on roll, pitch and yaw, covering the first three harmonics of each motor. But the docs say frame or prop resonances, which show up as fixed-frequency lines, won't be removed by RPM filtering; keep the dynamic notch for those ([Betaflight: DShot RPM Filtering](https://betaflight.com/docs/wiki/guides/current/DSHOT-RPM-Filtering)). The 4.3 tuning notes go further: for a resonance at one fixed frequency across the whole throttle range, a manual static notch should outperform the dynamic notch ([Betaflight 4.3 Tuning Notes](https://betaflight.com/docs/wiki/tuning/4-3-Tuning-Notes)).

So the frequency from section 2 should show up in your log as a line that doesn't move with throttle. If it lines up, the model is roughly right. If not, check the arm clamps and screws first.

---

## 4. 碳纖維的非紅來源，要問到哪一層｜Non-Red Carbon Fiber: How Deep to Ask

台灣談無人機非紅供應鏈，大家先想到晶片、馬達磁鐵、電池。碳纖維比較少被提，但它的集中度不低。

根據 CompositesWorld 刊出的 ATA 2025 全球碳纖維市場報告，2025 年中國的碳纖維運轉產能是 171,080 噸，占全球 326,080 噸的 52.5%，第一次超過一半（[CompositesWorld](https://www.compositesworld.com/news/ata-2025-global-carbon-fiber-composites-market-report-documents-record-demand)）。這份報告的作者是廣州的產業顧問，數字我會當參考，但方向應該不會錯。

另一邊，規格表本身就會寫產地。前面用的 Toray T700S 規格表寫明生產地點是日本、美國、韓國和法國（[Toray T700S 規格表](https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf)）。台灣也有自己的碳纖維產能：天下雜誌 6 月的專訪提到，台塑有碳纖自主產能，正把熱塑性碳纖複材 PAEK 推向無人機，一家台灣無人機業者今年 2 月已經用這種材料做的零件試飛；台塑主管也說，目前 PAEK 全球九成產能在中國（[天下雜誌](https://www.cw.com.tw/article/5141805)）。

我的習慣是把碳纖維機架拆成至少四層，**纖維 → 預浸料或織布 → 板材或管材 → 切割加工**，非紅要每一層都問得出來。很多板材廠講得出自己在哪裡壓板，但講不出纖維是哪一家、哪個牌號。精密機械研究發展中心 11 月的報告也把 BOM 追溯、材料履歷列為進入國防與航太供應鏈的門檻，並指出國防部規劃量最大的甲式 FPV 需要的是複材切割與高速加工（[PMC 產調報告](https://www.pmc.org.tw/tw/results/show.aspx?kind=7&num=39)）。

還有一個沒解的問題：「非紅」到底要追到多上游。天下雜誌 10 月的報導引述 DSET 的看法，台灣馬達、電芯的稀土原料主要還是來自中國，這算不算符合國外客戶的要求，還要釐清（[天下雜誌](https://www.cw.com.tw/article/5143394)）。碳纖維往上還有原絲和石化原料，同樣的問題遲早會被問到。我的建議是先把能追的追到纖維牌號和產地，文件留好，定義改了也不用重來。

When Taiwan talks about non-red drone supply chains, people think chips, motor magnets and batteries first. Carbon fiber gets less attention, but it's concentrated too.

According to the ATA 2025 global carbon fiber report published by CompositesWorld, China's operational carbon fiber capacity reached 171,080 tonnes in 2025, 52.5% of the global 326,080 tonnes, the first time over half ([CompositesWorld](https://www.compositesworld.com/news/ata-2025-global-carbon-fiber-composites-market-report-documents-record-demand)). The author is a Guangzhou-based industry consultant, so I treat the exact figure as a reference, but the direction is clear.

Data sheets also state origin. The Toray T700S sheet lists manufacturing in Japan, the US, Korea and France ([Toray T700S data sheet](https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf)). Taiwan has its own capacity: a CommonWealth Magazine interview in June said Formosa Plastics makes its own carbon fiber and is pushing a thermoplastic carbon-fiber PAEK compound into drones, with a Taiwanese drone maker flying parts made from it in February; a Formosa manager also said about 90% of global PAEK capacity is in China ([CommonWealth](https://www.cw.com.tw/article/5141805)).

I split a carbon frame into at least four layers, **fiber → prepreg or fabric → plate or tube → cutting and machining**, and "non-red" means you can answer for each one. Many plate makers can tell you where they press plates but not whose fiber or which grade. A November report from Taiwan's Precision Machinery Research & Development Center lists BOM traceability and material records as the entry ticket to defense and aerospace supply chains, and notes that the largest planned category, the "Type A" FPV, mainly needs composite cutting and high-speed machining ([PMC](https://www.pmc.org.tw/tw/results/show.aspx?kind=7&num=39)).

One open question: how far upstream does "non-red" go? An October CommonWealth report quoted DSET noting that rare-earth raw materials for Taiwanese motors and cells still mostly come from China, and whether that satisfies foreign buyers is unclear ([CommonWealth](https://www.cw.com.tw/article/5143394)). Carbon fiber has precursor and petrochemical layers above it, and the same question will come. My advice: trace what you can down to fiber grade and origin now and keep the paperwork, so a definition change doesn't send you back to zero.

---

## 5. 選機架前的檢查清單｜Checklist Before You Pick a Frame

- **先問疊層和實測模數，不要只看「T700」。** 纖維牌號只是起點。
- **算一次機臂頻率。** 用第 2 節的公式，代你自己的管徑、臂長、馬達重量，看它離懸停轉速多遠。
- **看鎖孔和機臂根部。** 碳纖維垂直纖維方向很弱，這兩處最容易先壞。
- **天線伸出碳板，電線包好切邊。**
- **第一次飛就開日誌。** ArduPilot 看 VIBE 和 Clip，PX4 看 Flight Review 的 FFT，Betaflight 看 Blackbox 頻譜，找那條不跟油門走的線。
- **非紅文件追到纖維牌號和產地。**

- **Ask for the layup and measured modulus, not just "T700."** The fiber grade is only the start.
- **Run the arm frequency once.** Use section 2 with your tube, arm length and motor mass, and see how far it sits from hover RPM.
- **Inspect bolt holes and arm roots.** Carbon is weak across the fiber; these fail first.
- **Antennas outside the carbon, wire edges protected.**
- **Log from the first flight.** VIBE and Clip in ArduPilot, Flight Review FFT in PX4, Blackbox spectrum in Betaflight; look for the line that doesn't move with throttle.
- **Trace non-red paperwork down to fiber grade and origin.**

---

## 工程師重點｜Engineer's Takeaways

1. **機架是控制迴路的一部分。** 機臂撓曲會變成振動和延遲。ArduPilot 要機臂越硬越好，PX4 寫明先修硬體、再調濾波。
   **The frame is part of the control loop.** Arm flex becomes vibration and latency. ArduPilot wants arms as rigid as possible; PX4 says fix hardware before tuning filters.
2. **碳纖維數字要看層級和方向。** 纖維 230 GPa，單向複材順纖維 134 GPa，垂直纖維強度只剩 81 MPa。
   **Read carbon fiber numbers by layer and direction.** 230 GPa fiber, 134 GPa UD along the fiber, 81 MPa strength across it.
3. **非紅要追到纖維。** 中國占全球碳纖維產能過半，規格表的產地和纖維牌號要留在文件裡。
   **Non-red goes down to the fiber.** China holds over half of global capacity; keep fiber grade and origin in your records.

---

## 下週預告｜Next Week

下一篇接著談螺旋槳：直徑、螺距和效率，這週算的一倍頻和槳葉通過頻率，下週會從槳的那一端再看一次。｜Next: propeller selection, diameter, pitch and efficiency, looking at this week's 1× and blade-pass frequencies from the prop side.

---

## 本週無人機大新聞｜This Week's Big Drone News

### 1. 國防預算解鎖：信天翁 II 首年 16.75 億，委製、商購案重新開出｜Taiwan's Budget Unlocks: NT$1.675B for Albatross II, Drone Procurement Restarts

DIGITIMES 11/24 報導，立法院通過國造軍用無人機信天翁 II（Albatross II）首年經費新台幣 16.75 億元（約 5,096 萬美元），可以啟動初期量產（[DIGITIMES](https://www.digitimes.com/news/a20261124PD219/taiwan-funding-production-budget-military.html)）。同一天的中文報導指出，隨著預算到位，原本受限的委製、商購案重新推進，長航程、濱海攻擊與監偵型無人機、戰術型小型無人機，以及無人水面、水下載具的採購需求陸續開出（[DIGITIMES 中文](https://www.digitimes.com.tw/tech/dt/n/shwnws.asp?id=0000775782_BZA6GTHY933CKW12KPD8H)）。

一次開這麼多條產品線，我猜結構件和複材加工的產能會比飛控先被擠到。

DIGITIMES reported on November 24 that the legislature approved NT$1.675 billion (about US$50.96 million) in first-year funding for the domestically developed Albatross II military drone, enough to start initial production ([DIGITIMES](https://www.digitimes.com/news/a20261124PD219/taiwan-funding-production-budget-military.html)). A same-day Chinese-language report said that with budgets in place, contracted and commercial drone purchases are moving again, with requirements coming out for long-range, littoral strike and surveillance drones, small tactical drones, and surface and underwater vehicles ([DIGITIMES Chinese](https://www.digitimes.com.tw/tech/dt/n/shwnws.asp?id=0000775782_BZA6GTHY933CKW12KPD8H)).

With this many product lines opening at once, my guess is that structures and composite machining capacity get squeezed before flight controllers do.

### 2. 台灣無人機的兩組數字：註冊 4.2 萬架，出口 21 萬架｜Two Sets of Taiwan Drone Numbers: 42,000 Registered, 210,000 Exported

民航局 11/23 辦國際無人機及先進空中交通論壇。局長何淑萍說，截至今年 6 月底，國內無人機註冊數超過 4.2 萬架，累計核准飛航活動超過 3 萬件（[工商時報](https://www.ctee.com.tw/news/20261123701227-430104)），其中超過八成仍是空拍。交通部次長林國顯說，政府已盤點 18 處測試場域，也和軍方協調嘉義水上機場、屏東恆春機場給大型無人機測試（[NOWnews](https://www.nownews.com/news/6894719)）。

另一組數字來自出口。外交部次長陳明祺 11/26 結束加拿大行程時說，加拿大將組「無人與自主技術研發合作代表團」，預計 2027 年 1 月 25 日到 28 日訪台；報導引用官方統計，台灣無人機產值 2025 年 129 億元，出口量從 2024 年 3,500 架增加到 2025 年 12.2 萬架，2026 年前 7 個月已達 21 萬架（[經濟日報／中央社](https://money.udn.com/money/story/7307/9906095)）。代表團想談的領域裡，有一項是「電力、電池及輕量化材料」。

兩組數字放在一起看：國內註冊 4.2 萬架、多數拿來空拍，出口光今年前 7 個月就 21 萬架。產業重心已經在外銷和國防。

Taiwan's Civil Aeronautics Administration held its international drone and AAM forum on November 23. Director General Ho Shu-ping said registered drones exceeded 42,000 as of end-June, with more than 30,000 flight activities approved ([Commercial Times](https://www.ctee.com.tw/news/20261123701227-430104)); over 80% of activity is still aerial photography. Deputy transport minister Lin Kuo-hsien said the government has identified 18 test sites and is coordinating with the military to use Chiayi Shuishang and Pingtung Hengchun airports for large-drone testing ([NOWnews](https://www.nownews.com/news/6894719)).

The other numbers are exports. Deputy foreign minister Chen Ming-chi, wrapping up a Canada trip on November 26, said Canada will send an "Unmanned and Autonomous Technologies R&D Partnering Delegation" to Taiwan on January 25–28, 2027. Citing official statistics, the report said Taiwan's drone output was NT$12.9 billion in 2025, exports rose from 3,500 units in 2024 to 122,000 in 2025, and reached 210,000 in the first seven months of 2026 ([Economic Daily News/CNA](https://money.udn.com/money/story/7307/9906095)). "Power, batteries and lightweight materials" is on the delegation's list.

Put side by side: 42,000 registered at home, mostly for photography, versus 210,000 exported in just the first seven months of this year. The center of gravity is exports and defense.

### 3. 美國 DIU 長程打擊挑戰：最高 5 億美元，單價目標 25 萬美元以下｜DIU Extended Range Strike Gauntlet II: Up to $500M, Sub-$250K Unit Cost

美國國防創新單位（DIU）公告「Drone Dominance：Extended Range Strike Gauntlet II」，找技術成熟度 TRL 7 以上、從地面或海面發射的中、長程單向攻擊無人機。長程級要 600 海里以上、酬載至少 25 磅，量產後單架全備成本（all-up flyaway）25 萬美元以下，換算每次成功打擊的成本低於 50 萬美元；中程級 20–600 海里、酬載至少 7 磅，單架 13 萬美元以下、每次成功打擊低於 30 萬美元。系統還要在 GNSS 和通訊被干擾下仍能工作。提案 12/7 截止，2027 年 3 月中在政府靶場測試，跑完所有測試項目的公司各得 50 萬美元；整體預算最高 5 億美元，含獎金與後續轉移（[DIU 公告](https://www.diu.mil/work-with-us/submit-solution/PROJ00725)）。

公告裡的成本還要算進發射設備、地面站和軟體授權。成本工程直接寫進規格，這點我覺得很值得台灣的採購文件參考。

The US Defense Innovation Unit posted "Drone Dominance: Extended Range Strike Gauntlet II," seeking TRL 7+ surface-launched medium- and long-range one-way attack drones. Long range means 600+ nautical miles, at least 25 lb payload, a sub-$250,000 all-up flyaway cost at scale and under $500,000 per successful effect; medium range is 20–600 nm, 7 lb, under $130,000 and under $300,000 per effect. Systems must work with GNSS and links jammed. Submissions close December 7; testing is at a government range in mid-March 2027, and every company that attempts all test cards gets $500,000. Up to $500 million is budgeted for prizes and follow-on transition ([DIU solicitation](https://www.diu.mil/work-with-us/submit-solution/PROJ00725)).

The solicitation's cost also counts launch equipment, ground stations and software licenses. Cost engineering written straight into the spec is worth borrowing for Taiwan's procurement documents.

### 4. 美國國防部找通用、福特幫忙量產無人機零件｜Pentagon Talks to GM and Ford About Mass-Producing Drone Parts

路透 11/24 報導，華爾街日報稱美國國防部正和通用汽車、福特等製造商洽談，請它們供應致動器、引擎、感測器、光達等零件給無人機公司，協助大量生產；通用汽車在評估要不要做無人機馬達。福特證實和國防部談過，但說內容是軍用車輛和衛星；通用沒有評論報導（[路透，經 Investing.com](https://www.investing.com/news/stock-market-news/pentagon-in-talks-with-general-motors-and-ford-on-military-drones-wsj-reports-5047560)）。

車廠擅長的是零件的量產品質和成本，這正是無人機從幾百架走到幾十萬架時最缺的。

Reuters reported on November 24 that, according to the Wall Street Journal, the Pentagon is talking with GM, Ford and other manufacturers about supplying actuators, engines, sensors and lidar to drone companies to help mass production, and GM is weighing making drone motors. Ford confirmed talks with the Pentagon but said they focused on military vehicles and satellites; GM declined to comment on the report ([Reuters via Investing.com](https://www.investing.com/news/stock-market-news/pentagon-in-talks-with-general-motors-and-ford-on-military-drones-wsj-reports-5047560)).

Automakers are good at parts quality and cost at volume, which is exactly what's missing when drones go from hundreds to hundreds of thousands.

### 5. 烏克蘭稱首次用雷射擊落俄軍噴射無人機｜Ukraine Says Laser Downed a Russian Jet-Powered Drone

自由時報 11/26 綜合彭博和基輔獨立報報導，烏克蘭總統的國防科技顧問貝斯克雷斯特諾夫 11/25 說，部署在關鍵基礎設施的「閃光」（Blysk）雷射防空系統擊落一架俄軍噴射動力「天竺葵」無人機。他說現在談量產還太早，系統仍在測試。報導說系統輸出約 4 kW、有效射程約 1 公里，但容易受天候影響（[自由時報](https://news.ltn.com.tw/news/world/breakingnews/5654531)）。

4 kW、1 公里的距離很短。我比較會把它看成點防禦的一層，不會取代攔截機。

Liberty Times, citing Bloomberg and the Kyiv Independent, reported that Ukrainian presidential defense-tech adviser Serhii Beskrestnov said on November 25 that the Blysk laser system protecting critical infrastructure shot down a jet-powered Russian Geran drone. He said it's too early to talk about mass production; the system is still in testing. Reports put it at about 4 kW with roughly 1 km effective range, and weather-sensitive ([Liberty Times](https://news.ltn.com.tw/news/world/breakingnews/5654531)).

4 kW and 1 km is short range. I'd read it as one layer of point defense, not a replacement for interceptors.

### 其他值得一看｜Also Worth a Look

- 日本 Terra Drone 11/26 宣布，完成防衛裝備廳採用的 AI 自律迎擊無人機 Terra B1 生產與交付，從量產契約到交付約 3 個月，含電池、充電器、控制軟體、地面站和通訊模組（[日經／新聞稿](https://www.nikkei.com/article/DGXZRSP715810_W6A121C2000000/)）。｜Terra Drone delivers Terra B1 interceptors to Japan's ATLA about three months after contract.
- 日本 Prodrone 11/24 完成 18.4 億日圓 Series D，累計募資超過 45 億日圓（含次級交易），用在愛知縣量產國產無人機（[LOGI-BIZ](https://online.logi-biz.com/153071/)）。｜Prodrone closes a ¥1.84B Series D for domestic production in Aichi.
- 德國國防部長 11/24 宣布撥約 3,400 萬歐元，由 TAF Industries 和 Wingcopter 的德國合資公司量產烏克蘭 Babka 偵察機；Babka 約 3 公斤、翼展 1.3 公尺、續航最長 3 小時（[Militarnyi](https://militarnyi.com/en/news/germany-34-million-production-ukrainian-babka-drones/)）。｜Germany funds about €34M to build Ukraine's Babka recon drone in Germany.
- 法國 11/25 啟動反無人機「協定」，併入既有無人機協定，執行到 2027 年夏末；無人機協定目前約有 200 個夥伴（[Defense News](https://www.defensenews.com/global/europe/2026/11/27/france-kicks-off-defense-industry-pact-to-build-up-counter-drone-efforts/)）。｜France launches a counter-drone pact with industry, running to late summer 2027.
- Walmart 和 Wing 計畫 2027 年起在洛杉磯的 Walmart 門市設點送貨；Wing 小型機重 11 磅、載重最多 2.75 磅、航程 12 英里（[洛杉磯時報](https://www.latimes.com/business/story/2026-11-26/walmart-delivery-drones-are-set-to-touch-down-in-los-angeles)）。｜Walmart and Wing plan Los Angeles drone delivery hubs through 2027.

---

## 下週可能發展｜What to Watch Next Week

- **12/7（一）DIU 長程打擊挑戰提案截止**（美東時間）。｜**Dec 7:** submissions close for DIU's Extended Range Strike Gauntlet II.（[DIU](https://www.diu.mil/work-with-us/submit-solution/PROJ00725)）
- **12/7 FAA Part 108（BVLOS）法定期限。** 規則 7/10 起在白宮 OIRA 審查，還沒公布；12/7 是法定期限，不是公布日。｜**Dec 7:** Part 108's statutory deadline; still at OIRA since July 10, and the date is not a publication date.（[National Drone Centre](https://nationaldronecentre.com/faa-part-108-paperwork-records-system-before-rule/)）
- **12 月 空軍 MQ-9B 接裝典禮**，日期未公布；首批 2 架 9/14 在花蓮首飛。｜**December:** Taiwan Air Force plans an MQ-9B acceptance ceremony; date not announced.（[中央社／聯合新聞網](https://udn.com/news/story/10930/9894494)）
- **12/15 海軍 280 架垂直起降無人機開標。**｜**Dec 15:** bids open for the Navy's 280 VTOL drones.（[自由軍武頻道](https://def.ltn.com.tw/article/breakingnews/5643200)）

---

**Albert｜無人機工程師｜Drone Engineer**

履歷｜Resume：[cwliao.com](https://cwliao.com)

連載頁｜Series：[無人機開發 52 週｜Drone Dev in 52 Weeks](__BASE__series/drone/index.html)
