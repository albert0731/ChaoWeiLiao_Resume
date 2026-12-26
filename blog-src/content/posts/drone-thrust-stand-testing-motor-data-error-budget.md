---
title: "推力台實測：怎麼量出可信的馬達數據，誤差從哪裡來"
titleEn: "Thrust Stand Testing: How to Get Motor Data You Can Trust"
date: "2026-12-19"
slug: drone-thrust-stand-testing-motor-data-error-budget
series: drone
draft: false
tags: ["無人機開發 52 週", "推力測試", "推力台", "馬達效率", "誤差分析", "thrust stand"]
excerpt: "推力台實測：先講推力、扭力、電壓、電流、轉速怎麼換成 g/W 和效率，再列荷重元、牆面效應、線材、溫度的誤差，最後接到飛控的推力曲線。附本週新聞。"
excerptEn: "Thrust stand testing for drones: turn thrust, torque, voltage, current and rpm into g/W, budget the errors, and feed the curve to the flight controller."
coverImage: "__BASE__assets/images/drone/w51-thrust-stand-error-budget.png"
---

**摘要：** 推力台是少數能讓你自己驗證馬達和螺旋槳數據的工具，但它量出來的數字能信到什麼程度，要看你怎麼架、怎麼校、怎麼讀。這篇先把推力、扭力、電壓、電流、轉速五個量換成 g/W 和效率，再用荷重元的規格和一組示範計算，把誤差一項一項攤開：荷重元本身、牆面和地面效應、線材拉扯、繞組溫度、空氣密度。最後講步進測試的做法，以及測出來的曲線怎麼交給飛控。後半是本週無人機新聞與下週看點。

**Summary:** A thrust stand is one of the few tools that lets you check motor and propeller data yourself, but how far you can trust its numbers depends on how you mount it, calibrate it and read it. This post turns thrust, torque, voltage, current and rpm into g/W and efficiency, then lays out the error budget with load cell specs and a worked example: the load cell itself, wall and ground effect, cable drag, winding temperature and air density. It ends with how to run a step test and how to hand the resulting curve to the flight controller. The second half covers this week's drone news and what to watch next.

---

## 開場：不信別人的曲線，就得自己量｜Opening: If You Don't Trust Their Curve, Measure Your Own

[螺旋槳選型那一篇](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)最後列了靜推力測試要量的五個量。那時只講「要量什麼」，沒講「量出來的數字能不能信」。這篇補這一半。

這篇把推力台當成一台儀器來講：它量的是什麼、每個感測器有多準、哪些誤差不是儀器的問題而是你架設的問題，以及量完的曲線要怎麼拿去用。讀完你可以自己列一張誤差預算表，知道一個 g/W 的數字後面該掛幾個百分點的不確定度。

ArduPilot 的調參文件講得很直接：如果你在做專業機型，應該投資一台推力台，量出你的馬達、電調和螺旋槳組合在不同油門下的真實推力；文件還說不要相信製造商給的推力曲線，因為它們常常不準（[ArduPilot：Setting Up for Tuning](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)）。那為什麼自己量的就比較準？因為你知道自己怎麼量的，也能算出它的誤差。這就是這篇要做的事。

The [propeller selection post](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html) ended with the five quantities a static thrust test has to record. It said what to measure, not whether the numbers can be trusted. This post covers that half.

This post treats the thrust stand as an instrument: what it measures, how accurate each sensor is, which errors come from your setup rather than the instrument, and what to do with the curve afterward. By the end you should be able to draw up an error budget and know how many percentage points of uncertainty to hang on a g/W figure.

ArduPilot's tuning guide is blunt about it: if you're setting up a professional aircraft you should invest in a thrust stand and measure true thrust for your motor, ESC and propeller as throttle varies, and it says not to trust manufacturer thrust curves because they are frequently inaccurate ([ArduPilot: Setting Up for Tuning](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)). Why is your own measurement better? Because you know how it was made, and you can put a number on its error. That's what this post is for.

---

## 1. 推力台到底量了什麼｜What a Thrust Stand Actually Measures

Tyto Robotics 的教學把需要記錄的量列得很清楚：電壓、電流、油門輸入、扭力、轉速，加上推力。有了這些，就能算出（[Tyto Robotics：How to Measure Brushless Motor and Propeller Efficiency](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)）：

- 機械功率（W）= 扭力（Nm）× 轉速（rad/s）
- 電功率（W）= 電壓（V）× 電流（A）
- 馬達效率 = 機械功率 ÷ 電功率
- 螺旋槳效率（g/W）= 推力（g）÷ 機械功率
- 系統效率（g/W）= 螺旋槳效率 × 馬達效率

這裡有兩個容易漏看的細節。第一，機械功率同時是馬達的輸出和螺旋槳的輸入，因為槳直接接在馬達軸上，所以扭力一定要量，沒有扭力就分不開馬達和槳。第二，Tyto 的工作人員在同一頁留言裡回覆，教學裡的「馬達效率」其實是馬達加電調的效率，而系統效率才包含整套東西（[同一篇文章的留言區](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)）。你拿到的「馬達效率」，電調的損耗也在裡面。

Tyto Robotics' tutorial lists what to record: voltage, current, throttle command, torque and rpm, plus thrust. From those you get ([Tyto Robotics: How to Measure Brushless Motor and Propeller Efficiency](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)):

- Mechanical power (W) = torque (Nm) × speed (rad/s)
- Electrical power (W) = voltage (V) × current (A)
- Motor efficiency = mechanical power ÷ electrical power
- Propeller efficiency (g/W) = thrust (g) ÷ mechanical power
- System efficiency (g/W) = propeller efficiency × motor efficiency

Two details are easy to miss. First, mechanical power is both the motor's output and the propeller's input, since the prop sits directly on the shaft, so you must measure torque; without it you can't separate motor from prop. Second, a Tyto staff member says in the comments on that page that the "motor efficiency" in the tutorial is really motor plus ESC, and that system efficiency covers the whole chain ([comments on the same article](https://www.tytorobotics.com/blogs/articles/how-to-measure-brushless-motor-and-propeller-efficiency)). The "motor efficiency" you get has the ESC losses baked in.

---

## 2. 荷重元：力是怎麼變成數字的｜Load Cells: How Force Becomes a Number

推力台裡真正量力的是荷重元。Tyto 的 Series 1585 用一顆 5 kg 的荷重元量推力、兩顆 2 kg 的量扭力（組裝手冊寫的是 Series 1580/1585 共用的結構；[RCbenchmark 組裝手冊](https://usersmanualguide.com/rcbenchmark/measuring-instrument/1580-series/user-manual/1b454)）。規格書上會看到幾個詞，先把定義對齊。以下照荷重元廠商 Interface 的術語表（[Interface：Load Cell Terms, Definitions & Abbreviations](https://www.interfaceforce.com/wp-content/uploads/Load-Cell-Terms-Definitions.pdf)）：

- **非線性（nonlinearity）：** 某個負載下的輸出，和最小到最大負載之間那條直線的差，通常用滿量程的百分比（%FS）表示。
- **遲滯（hysteresis）：** 同一個負載，從最大往下降時的輸出，和從最小往上升時的輸出之差，也是 %FS。
- **潛變（creep）：** 負載不變、環境不變，輸出隨時間慢慢漂移。通常用施加負載的百分比，加上一段指定時間來表示。

這三個詞對推力台的意思很具體。非線性和遲滯決定低油門和高油門量到的推力，能不能用同一條校正線換算。潛變決定你跑完一輪測試，回到零油門時，讀數會不會已經不是零。我的習慣是每輪測試前後各記一次零點，這個差就是你這輪的漂移量。

The load cells do the actual force measuring. The Series 1585 uses one 5 kg load cell for thrust and two 2 kg cells for torque (the assembly manual covers the Series 1580/1585 shared structure; [RCbenchmark assembly manual](https://usersmanualguide.com/rcbenchmark/measuring-instrument/1580-series/user-manual/1b454)). A datasheet throws a few terms at you, so let's pin them down using the load cell maker Interface's glossary ([Interface: Load Cell Terms, Definitions & Abbreviations](https://www.interfaceforce.com/wp-content/uploads/Load-Cell-Terms-Definitions.pdf)):

- **Nonlinearity:** the difference between the output at a given load and the straight line drawn between minimum and maximum load output, usually in percent of full scale (%FS).
- **Hysteresis:** the difference between the output at a given load coming down from maximum and the output at the same load going up from minimum, also in %FS.
- **Creep:** drift of the output over time with constant load and constant environment, normally stated as a percentage of applied load over a specified interval.

For a thrust stand these mean something concrete. Nonlinearity and hysteresis decide whether one calibration line works for both low and high throttle. Creep decides whether, after a full run, the reading at zero throttle is still zero. I log the zero before and after every run; the difference is that run's drift.

---

## 3. 規格書的小字：容許誤差怎麼讀｜Reading the Fine Print on Accuracy

Series 1585 的資料表寫的推力範圍是 ±5 kgf、容許誤差「0.5% ∓ 0.001 kgf」（原文用 ∓，意思是加減）；扭力 ±2 Nm、「0.5% ∓ 0.001 Nm」；電壓 0.5%、電流 1%、轉速 1 eRPM（電轉速，要換成機械轉速；[Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)）。不過產品型錄對同一台機型的轉速精度寫的是 ±1% R.O.（[Tyto Robotics 產品型錄](https://cdn.rcbenchmark.com/landing_pages/Manuals/Product%20Catalog.pdf)）。同一份資料表也寫了，扭力精度只適用於 2020 年 1 月之後生產、或使用剛性金屬片連接器的機型；舊的鉸鏈設計是 0.5% ∓ 0.01 Nm。

這種寫法最容易讓人讀錯的地方，是那個常數項。讀值越小，常數項占的比例越大。另外，Tyto 的產品型錄對同一台 1585 寫的是「±0.5% R.O.」，也就是額定輸出的百分比（[Tyto Robotics 產品型錄](https://cdn.rcbenchmark.com/landing_pages/Manuals/Product%20Catalog.pdf)）。兩種寫法差很多：如果是額定輸出的 0.5%，5 kgf 滿量程就是 ±0.025 kgf，在 0.5 kgf 的推力上會是 5%；如果是資料表寫的「讀值的 0.5% 加 0.001 kgf」，同一個點是 0.7%。我不確定型錄是不是簡寫，買之前我會直接問廠商，並且用自己的砝碼驗一次。（這段的比較是我的推算；兩個數字的前提寫在上面。）

下面把資料表那一種讀法拿來做一組**示範計算，不是實測**。

- 對象：10 英寸槳，每顆推力 0.5 kgf，海平面 ρ = 1.225 kg/m³。動量理論給出的理想功率是 30.8 W（槳盤負載算法見[螺旋槳選型那一篇](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)）。
- 假設 figure of merit（FM）= 0.6、轉速 6,000 rpm。這兩個都是**假設**，不是任何一顆槳的實測值。軸功率 = 30.8 ÷ 0.6 ≈ 51.4 W，角速度 628 rad/s，扭力 ≈ 0.082 Nm，螺旋槳效率 ≈ 9.7 g/W。
- 推力誤差：0.5% × 0.5 kgf + 0.001 kgf = 0.0035 kgf，約 0.7%。
- 扭力誤差：0.5% × 0.082 Nm + 0.001 Nm ≈ 0.0014 Nm，約 1.7%。
- 轉速誤差：取產品型錄較保守的 1%（若依資料表 1 eRPM，在 6,000 rpm 下幾乎可忽略）。

NIST 的不確定度指南（TN 1297）說，把各項標準不確定度用方根相加（root-sum-of-squares）合成；NIST 的慣例是再乘涵蓋因子 k = 2 得到擴充不確定度（[NIST TN 1297](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-c-nist-technical-communications-program)）。我偷懶，直接把規格書的容許值當成標準不確定度，等於高估一點：√(0.7² + 1.7² + 1²) ≈ 2.1%。換句話說，這組假設下，9.7 g/W 大約要寫成 9.7 ± 0.2 g/W，而且這只算了儀器，沒算下面第 4 節的架設誤差。

同一組假設改用 1580 的常數項（推力 0.005 kgf、扭力 0.005 Nm；那份資料表把這種寫法解釋成「測量值的百分比加上一個常數」，讀值取樣率約 8 Hz；[Series 1580 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201580%20Datasheet.pdf)），這是示範計算：推力誤差變 1.5%，扭力誤差變 6.6%，合成 √(1.5² + 6.6² + 1²) ≈ 6.8%（9.7 ± 0.7 g/W）。**低扭力的小馬達，扭力的常數項會把整個誤差預算吃掉。** 這是這組示範算出來最有用的結論。

The Series 1585 datasheet gives thrust ±5 kgf with tolerance "0.5% ∓ 0.001 kgf" (the datasheet uses ∓ for plus-or-minus), torque ±2 Nm with "0.5% ∓ 0.001 Nm", voltage 0.5%, current 1% and speed 1 eRPM (electrical rpm, which must be converted to mechanical rpm; [Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)). The product catalog, however, lists speed accuracy as ±1% R.O. ([Tyto Robotics product catalog](https://cdn.rcbenchmark.com/landing_pages/Manuals/Product%20Catalog.pdf)). The same datasheet says the torque accuracy only applies to units built after January 2020 or with the rigid sheet-metal connector; the older hinged design was 0.5% ∓ 0.01 Nm.

The constant term is where people misread. The smaller the reading, the bigger its share. Also, Tyto's product catalog lists the same 1585 as "±0.5% R.O.", meaning percent of rated output ([Tyto Robotics product catalog](https://cdn.rcbenchmark.com/landing_pages/Manuals/Product%20Catalog.pdf)). The two readings differ a lot: 0.5% of rated output on a 5 kgf range is ±0.025 kgf, which is 5% of a 0.5 kgf thrust, while the datasheet's "0.5% of reading plus 0.001 kgf" is 0.7% at the same point. I can't tell whether the catalog is shorthand, so before buying I'd ask the vendor directly and check with my own weights. (That comparison is my own arithmetic from the two quoted figures above.)

Here is a **demo calculation, not a measurement** using the datasheet reading.

- Subject: a 10 in prop at 0.5 kgf per rotor, sea-level ρ = 1.225 kg/m³. Momentum theory gives an ideal power of 30.8 W (disk loading math in the [propeller selection post](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)).
- Assume figure of merit (FM) = 0.6 and 6,000 rpm. Both are **assumptions**, not measured values for any real prop. Shaft power = 30.8 ÷ 0.6 ≈ 51.4 W, angular speed 628 rad/s, torque ≈ 0.082 Nm, propeller efficiency ≈ 9.7 g/W.
- Thrust error: 0.5% × 0.5 kgf + 0.001 kgf = 0.0035 kgf, about 0.7%.
- Torque error: 0.5% × 0.082 Nm + 0.001 Nm ≈ 0.0014 Nm, about 1.7%.
- Speed error: take the catalog's more conservative 1% (the datasheet's 1 eRPM is negligible at 6,000 rpm).

NIST's uncertainty guide (TN 1297) says to combine standard uncertainties by root-sum-of-squares, and by NIST convention to multiply by a coverage factor k = 2 for the expanded uncertainty ([NIST TN 1297](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-c-nist-technical-communications-program)). I'm lazy and treat the datasheet tolerances directly as standard uncertainties, which overestimates a bit: √(0.7² + 1.7² + 1²) ≈ 2.1%. So under these assumptions 9.7 g/W should be written about 9.7 ± 0.2 g/W, and that covers the instrument only, not the setup errors in section 4.

Redo the same assumptions with the 1580's constant terms (0.005 kgf for thrust, 0.005 Nm for torque; that datasheet defines this notation as a percentage of the measured value plus a constant, and lists an 8 Hz reading rate; [Series 1580 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201580%20Datasheet.pdf)), demo calculation: thrust error becomes 1.5%, torque error 6.6%, combined √(1.5² + 6.6² + 1²) ≈ 6.8% (9.7 ± 0.7 g/W). **On a small, low-torque motor, the torque constant term eats the whole error budget.** That is the single most useful thing this worked example shows.

---

## 4. 架設造成的誤差：比儀器更大的那幾項｜Setup Errors: Bigger Than the Instrument

Tyto 的資料表自己就寫了一句：測試的準確度取決於你的實驗架設；鬆掉的線和測試區裡的東西，會因為螺旋槳的地面效應影響準確度（[Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)）。我把常見的幾項分開講。

**（a）牆面、地面和下洗流。**
一篇小型四旋翼的牆面和地面效應研究，以螺旋槳半徑 R 當單位量距離，把牆面距離大於 10R 當成可忽略的遠場；地面效應的實驗裡，把距離大於 6R 當成脫離地面效應；他們用的力與力矩感測器不確定度在 1.25% 到 3.9% 之間，視工作點而定（[Ground, Ceiling and Wall Effect Evaluation of Small Quadcopters in Pressure-controlled Environments](https://doi.org/10.1007/s10846-024-02155-7)）。10 英寸槳半徑是 0.127 m，10R 是 1.27 m。

Tyto 的大型推力台手冊給了一個很具體的設計規則：槳尖到網狀牆面至少 12 英寸（300 mm）；實心牆面至少離槳尖一個半徑；下洗流方向的距離建議是最大槳徑的 5 倍，因為下洗流會產生嚴重的紊流，影響推力和扭力的準確度（[Tyto Series 1780 手冊](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201780%2075%20kgf%20v2.1%20User%20Manual.pdf)）。10 英寸槳（直徑 0.254 m）的 5 倍是 1.27 m。我自己的習慣是把槳裝成推式（pusher），讓下洗流往沒有支架的那一側吹，減少支架擋住氣流。

**（b）線材。**
Series 1580/1585 的手冊寫：晃動的線會讓推力和扭力量錯；線和電調要用束帶或雙面膠固定；馬達線如果很硬，高精度測量前要做扭力校正；拆過機構、動過線、或每兩個月，要重新校正（[RCbenchmark 組裝手冊](https://usersmanualguide.com/rcbenchmark/measuring-instrument/1580-series/user-manual/1b454)）。校正用的是隨附的 200 g 砝碼（[Tyto Series 1585 頁面](https://www.tytorobotics.com/pages/series-1580-1585)）。

**（c）繞組溫度。**
銅的電阻溫度係數大約每 K 0.4%：退火銅是 3.93 × 10⁻³ /K（[Wikipedia：Electrical resistivity and conductivity](https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity)）。下面是**示範計算，不是實測**：繞組從 25 °C 升到 85 °C（升 60 K），電阻會變成原來的 1 + 0.00393 × 60 ≈ 1.24 倍，也就是多 24%。同一個電流下，銅損跟著多 24%。這代表連續跑一個小時的測試，後半段的效率會比前半段差，和馬達本身好不好無關。Series 1585 能量繞組電阻（0.003 到 240 Ω，容許誤差 0.5%；[Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)），我會在每輪開始前和結束後各量一次，順手當溫升的記錄。

**（d）電壓下陷。**
ArduPilot 文件列出推力曲線不線性的三個常見原因，第一個就是油門上升時的電壓下陷（[ArduPilot：Setting Up for Tuning](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)）。測試時要把電壓一起記錄，我的做法是看每一階的電壓，如果高油門時掉太多，就改用內阻較小的電源再跑一次，兩組數據對照。

**（e）空氣密度。**
動量理論的理想功率和 √ρ 成反比（公式見[螺旋槳選型那一篇](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)）。標準大氣下海平面 15 °C 的空氣密度是 1.2250 kg/m³，35 °C 時是 1.1455 kg/m³（[Wikipedia：Density of air](https://en.wikipedia.org/wiki/Density_of_air)）。**示範計算：** 推力不變時，理想功率從 15 °C 到 35 °C 會多 1/√(1.1455/1.2250) − 1 ≈ 3.4%。所以夏天和冬天量的 g/W 不能直接對比，每次測試要記氣溫和氣壓。

![推力台誤差預算拆解：Series 1585（2.1%）與 Series 1580（6.8%）對照及五項架設誤差（示範計算，非實測）｜Thrust stand error budget: Series 1585 (2.1%) vs Series 1580 (6.8%) and five setup errors (demo calculation, not measured)](__BASE__assets/images/drone/w51-thrust-stand-error-budget.png)

Tyto's own datasheet says it plainly: test accuracy depends on your experimental setup, and loose wires and objects in the test area will affect accuracy through the propeller's ground effect ([Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)). Here are the common ones, one at a time.

**(a) Walls, ground and downwash.**
A study of wall and ground effects on small quadcopters measures distance in propeller radii R, treats a wall farther than 10R as negligible far field, and considers a distance above 6R to be out of ground effect in its ground-effect tests; the force/torque sensor uncertainty in that work ranges from 1.25% to 3.9% depending on the operating point ([Ground, Ceiling and Wall Effect Evaluation of Small Quadcopters in Pressure-controlled Environments](https://doi.org/10.1007/s10846-024-02155-7)). For a 10 in prop, R is 0.127 m, so 10R is 1.27 m.

Tyto's large-stand manual gives concrete design rules: at least 12 in (300 mm) from blade tips to mesh walls; solid walls at least one radius from the tip; and downwash clearance of five times the maximum propeller diameter, because downwash creates severe turbulence that hurts thrust and torque accuracy ([Tyto Series 1780 manual](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201780%2075%20kgf%20v2.1%20User%20Manual.pdf)). Five times a 10 in (0.254 m) prop is 1.27 m. My own habit is to mount the prop as a pusher so the downwash blows away from the stand arm rather than into the fixture.

**(b) Cables.**
The Series 1580/1585 manual says dangling wires cause thrust and torque errors, that wires and the ESC should be secured with tie-wraps or double-sided tape, that stiff motor wires call for a torque calibration before high-precision work, and that the stand should be recalibrated after disassembly, after moving wires, or every two months ([RCbenchmark assembly manual](https://usersmanualguide.com/rcbenchmark/measuring-instrument/1580-series/user-manual/1b454)). Calibration uses the included 200 g weight ([Tyto Series 1585 page](https://www.tytorobotics.com/pages/series-1580-1585)).

**(c) Winding temperature.**
Copper's temperature coefficient of resistance is roughly 0.4% per K: 3.93 × 10⁻³ /K for annealed copper ([Wikipedia: Electrical resistivity and conductivity](https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity)). Here is a **demo calculation, not a measurement**: windings heating from 25 °C to 85 °C (a 60 K rise) have 1 + 0.00393 × 60 ≈ 1.24 times the resistance, 24% more, so copper loss at the same current goes up 24%. A one-hour test will therefore show worse efficiency in its second half than its first, with nothing wrong with the motor. The Series 1585 can measure winding resistance (0.003 to 240 Ω, 0.5% tolerance; [Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)); I measure it before and after each run as a rough temperature log.

**(d) Voltage sag.**
ArduPilot lists three common causes of a nonlinear thrust curve, and the first is voltage sag as throttle goes up ([ArduPilot: Setting Up for Tuning](https://ardupilot.org/copter/docs/setting-up-for-tuning.html)). Log voltage with everything else. If it drops too far at high throttle, I rerun on a lower-impedance supply and compare the two sets.

**(e) Air density.**
Momentum theory's ideal power scales as 1/√ρ (formula in the [propeller selection post](__BASE__2026/12/drone-propeller-selection-diameter-pitch-efficiency.html)). Standard sea-level air at 15 °C is 1.2250 kg/m³, and at 35 °C it's 1.1455 kg/m³ ([Wikipedia: Density of air](https://en.wikipedia.org/wiki/Density_of_air)). **Demo calculation:** at fixed thrust, ideal power goes up by 1/√(1.1455/1.2250) − 1 ≈ 3.4% from 15 °C to 35 °C. A summer g/W and a winter g/W can't be compared directly, so log temperature and pressure on every run.

---

## 5. 步進測試怎麼跑｜How to Run a Step Test

Tyto 的測試教學把步進測試（step test）講成最簡單、也最容易重複的一種：定一個起點、終點、步數和每階的穩定時間；它的例子是油門從 25% 開始，每 5% 一階到 50%，每一階先穩定再取樣；好處是同一份腳本可以原樣再跑，換馬達或換槳時取樣點完全一樣（[Tyto Robotics：How to Test a Brushless Motor with a Thrust Stand](https://www.tytorobotics.com/blogs/articles/how-to-test-brushless-motors-and-propellers)）。另一種是掃描或斜坡測試（sweep / ramp）：油門連續上升，資料連續記錄，等於無限多階的步進測試；它適合看油門曲線和訊號混疊（同一篇）。

我自己會照這個順序跑，這是我的做法，不是哪個標準：

1. **先校正，再歸零。** 用已知砝碼校推力和扭力，記下當天的氣溫、氣壓。
2. **記一次冷態的繞組電阻和零點。**
3. **步進，由低到高，再由高到低各跑一遍。** 兩個方向的差，就是遲滯加上溫升加上電池下陷混在一起的結果，量不準的地方會在這裡露出來。
4. **每階取樣前先等穩，取一小段平均，不取單一筆。** 轉速、推力、扭力、電流都穩了才算。
5. **同一組跑兩次以上。** 兩次的差用來估隨機誤差，這部分在 NIST 的分類裡是用統計方法評估的 A 類（[NIST TN 1297](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-c-nist-technical-communications-program)）。
6. **最後再記一次零點和熱態電阻。**

Tyto's testing guide describes the step test as the simplest and most repeatable one: you set a start, an end, a number of steps and a settling time per step; its example runs throttle from 25% in 5% increments to 50%, letting the system settle at each step before sampling; because the same script reruns exactly, different motors or props are compared at identical points ([Tyto Robotics: How to Test a Brushless Motor with a Thrust Stand](https://www.tytorobotics.com/blogs/articles/how-to-test-brushless-motors-and-propellers)). The alternative is a sweep (ramp) test: throttle rises continuously while data is recorded, equivalent to a step test with infinitely many steps, useful for throttle-curve analysis and aliasing effects (same article).

This is the order I run things in. It's my own habit, not any standard:

1. **Calibrate, then zero.** Use known weights for thrust and torque; log the day's temperature and pressure.
2. **Log cold winding resistance and the zero reading.**
3. **Step up from low to high, then back down.** The gap between the two directions mixes hysteresis, heating and battery sag, and weak spots in the setup show up here.
4. **Wait for steady state at every step and average a short window, never a single sample.** Rpm, thrust, torque and current all have to be steady.
5. **Repeat the same run at least twice.** The difference estimates the random error, which NIST classes as a Type A component, evaluated statistically ([NIST TN 1297](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-c-nist-technical-communications-program)).
6. **Log the zero and the hot winding resistance again at the end.**

---

## 6. 曲線量好之後：交給飛控｜After the Curve: Hand It to the Flight Controller

量推力曲線除了比較哪顆槳好，還有一個更直接的用途：交給飛控。ArduPilot 的推力縮放文件說，Copter 內建的推力縮放，用來補償大多數電調和馬達的非線性推力輸出；預設曲線對幾乎所有組合都夠用，除非你量過實際的推力曲線，才需要改參數（[ArduPilot：Motor Thrust Scaling](https://ardupilot.org/copter/docs/motor-thrust-scaling.html)）。

曲線由兩個參數控制：`MOT_THST_EXPO`（0 是完全線性、1.0 是很彎，預設 0.65）和 `MOT_SPIN_MAX`（推力在接近最大時變平的位置，預設 0.95）。文件也警告：有些電調自帶線性化曲線，用預設的 0.65 會造成穩定性問題，需要用推力台量測來調，結果通常是 0 到 0.2（同一份文件）。文件列出的推力台是 RCbenchmark 和 Turnigy 的，量測要用電調額定的 PWM 範圍；參數可以用 ArduPilot 的 Thrust Expo 網頁工具，從推力台資料算出來（同一份文件）。工具頁面自己也提醒：兩端對不齊就不要硬追完美的擬合，重點是中段油門的線性（[ArduPilot Thrust Expo](https://firmware.ardupilot.org/Tools/WebTools/ThrustExpo/)）。

所以第 5 節的測試要用你實際飛行的電調設定、電池和電調額定的 PWM 範圍，別拿別的設定量出來的曲線代用。這是我的判斷，文件只要求用額定 PWM 範圍。

Measuring a thrust curve isn't only for ranking props; the more direct payoff is handing it to the flight controller. ArduPilot's thrust-scaling page says Copter includes motor thrust scaling to compensate for the non-linear thrust output of most ESCs and motors; the default curve should work for nearly all combinations, and the parameters shouldn't be changed unless the vehicle's actual thrust curve has been measured ([ArduPilot: Motor Thrust Scaling](https://ardupilot.org/copter/docs/motor-thrust-scaling.html)).

Two parameters control it: `MOT_THST_EXPO` (0 is perfectly linear, 1.0 very curved, default 0.65) and `MOT_SPIN_MAX` (where thrust flattens near the top, default 0.95). The page also warns that some ESCs have built-in linearizing curves, that the default 0.65 will then cause stability problems, and that thrust stand measurements typically lead to values of 0 to 0.2 (same page). It lists the RCbenchmark and Turnigy stands, says to measure within the ESC's rated PWM range, and points to ArduPilot's Thrust Expo web tool to compute the parameters from stand data (same page). The tool page itself says not to chase a perfect fit at the extremes; focus on mid-range throttle linearity ([ArduPilot Thrust Expo](https://firmware.ardupilot.org/Tools/WebTools/ThrustExpo/)).

So the section 5 test should use the ESC settings and battery you actually fly, with the ESC's rated PWM range; don't borrow a curve measured under other settings. That's my judgment; the docs only ask for the rated PWM range.

---

## 7. 對照產線：六軸力和力矩感測器｜Compare with Production Lines: Six-Axis Force/Torque Sensors

推力台只量兩種力：沿軸的推力和繞軸的扭力。工廠產線和機器人上常見的六軸力與力矩感測器，則是把三個方向的力和三個方向的力矩一次量完。以 ATI 的 Mini40 為例（SI-80-4 校正）：量程 80 N、4 Nm，Z 軸力的有效解析度 0.04 N、力矩 0.0005 Nm，取樣率 40 kHz，共振頻率 3,200 到 4,900 Hz，精度是滿量程的 0.75% 到 1.25%（[ATI Industrial Automation：Mini40](https://ati.novanta.com/product/mini40-force-torque-sensor/)）。ATI 還說它的校正可追溯到 NIST（[ATI：F/T Sensor Mini40](https://www.ati-ia.com/products/ft/ft_models.aspx?id=Mini40)）。

跟推力台比有兩點差別。第一，六軸感測器能看到側向力和彎矩，這在槳不平衡、馬達軸偏心的時候比只看推力更有用。第二，頻寬：Series 1585 的取樣最高約 80 Hz（[Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)），Mini40 的取樣率是 40 kHz（取樣率由資料擷取設備決定，ATI 頁面註明感測器取樣率等於 DAQ 總資料率除以六個通道；[ATI Industrial Automation：Mini40](https://ati.novanta.com/product/mini40-force-torque-sensor/)）。要在推力台上看到槳葉通過頻率（示範計算：6,000 rpm 的雙葉槳是 2 × 6,000 ÷ 60 = 200 Hz），80 Hz 的取樣率不夠；這件事我的判斷是，要看振動就用加速度計，不要靠推力台的讀值。

![推力台架設安全距離（10R／5D）、步進測試 6 步驟與六軸感測器對照｜Thrust stand clearance geometry (10R/5D), 6-step sequence, and 6-axis sensor comparison](__BASE__assets/images/drone/w51-step-test-clearance.png)

A thrust stand measures two things: thrust along the axis and torque about it. The six-axis force/torque sensors common on factory lines and robots measure force in three directions and torque about three axes at once. Take ATI's Mini40 (SI-80-4 calibration): range 80 N and 4 Nm, effective resolution of 0.04 N in Z force and 0.0005 Nm in torque, a 40 kHz sample rate, resonant frequencies of 3,200 to 4,900 Hz, and accuracy of 0.75% to 1.25% of full scale ([ATI Industrial Automation: Mini40](https://ati.novanta.com/product/mini40-force-torque-sensor/)). ATI also says its calibrations are traceable to NIST ([ATI: F/T Sensor Mini40](https://www.ati-ia.com/products/ft/ft_models.aspx?id=Mini40)).

Compared with a thrust stand, two differences. First, a six-axis sensor sees side forces and bending moments, which is more useful than thrust alone when a prop is unbalanced or a motor shaft is eccentric. Second, bandwidth: the Series 1585 samples at up to about 80 Hz ([Series 1585 Datasheet](https://cdn.rcbenchmark.com/landing_pages/Manuals/Series%201585%20Datasheet.pdf)), while the Mini40's rate is 40 kHz (the effective rate is set by the DAQ; ATI notes the sensor rate equals the DAQ's total data rate divided by its six channels; [ATI Industrial Automation: Mini40](https://ati.novanta.com/product/mini40-force-torque-sensor/)). To see blade-pass frequencies on a thrust stand (demo calculation: a two-blade prop at 6,000 rpm is 2 × 6,000 ÷ 60 = 200 Hz), 80 Hz sampling isn't enough; my judgment is to use an accelerometer for vibration and not rely on the stand's force readings.

---

## 8. 測試前的檢查清單｜Checklist Before You Run

- **先確認儀器的誤差寫法。** 是讀值的百分比加常數，還是額定輸出的百分比？不確定就用自己的砝碼驗。
- **槳裝成推式，離牆面至少 10R、地面至少 6R（保守取 10R），下洗流方向留 5 倍槳徑。** 取研究與廠商手冊裡比較保守的距離。
- **線材固定，馬達線硬就做扭力校正。** 動過線或拆過就重新校正。
- **記每階的電壓、電流、轉速、推力、扭力。** 缺扭力就分不開馬達和槳。
- **記氣溫、氣壓、冷態和熱態的繞組電阻。**
- **曲線要用實際飛行的電調設定、電池和 PWM 範圍量。**

- **Check how the instrument writes its error.** Percent of reading plus a constant, or percent of rated output? If unsure, verify with your own weights.
- **Mount the prop as a pusher, at least 10R from walls and 6R from the ground (10R to be conservative), with five prop diameters clear in the downwash.** Take the more conservative of the study and vendor manual.
- **Secure the cables; if the motor wires are stiff, do a torque calibration.** Recalibrate after moving wires or disassembling.
- **Log voltage, current, rpm, thrust and torque at every step.** Without torque you can't separate motor from prop.
- **Log temperature, pressure, and cold and hot winding resistance.**
- **Measure the curve with the ESC settings, battery and PWM range you actually fly.**

---

## 工程師重點｜Engineer's Takeaways

1. **推力、扭力、電壓、電流、轉速五個量一起記，才算得出 g/W 和效率。** 沒有扭力就分不開馬達和槳。
   **Record thrust, torque, voltage, current and rpm together to get g/W and efficiency.** Without torque you can't separate motor from prop.
2. **誤差預算要把架設誤差算進去。** 荷重元的容許誤差常含一個常數項，低扭力時它會主導；牆面、線材、溫度、空氣密度還要另外算。
   **Include setup errors in the budget.** Load cell tolerances often carry a constant term that dominates at low torque; walls, cables, temperature and air density come on top.
3. **曲線要用實際飛行的設定量，再交給飛控。** `MOT_THST_EXPO` 和 `MOT_SPIN_MAX` 是它最直接的用途。
   **Measure the curve under your real flight setup, then hand it to the flight controller.** `MOT_THST_EXPO` and `MOT_SPIN_MAX` are its most direct use.

---

## 下週預告｜Next Week

下一篇我想接著談電調：油門訊號是怎麼從類比的 PWM 一路變成數位協定的。這篇測出來的油門對推力曲線，要靠它才送得進馬達。｜Next I want to cover the ESC: how the throttle signal went from analog PWM to digital protocols. The throttle-to-thrust curve measured here only reaches the motor through it.

---

## 本週無人機大新聞｜This Week's Big Drone News

### 1. 國防部公告 321.9 億元 5 型無人機採購案，全機排除中國零組件｜Taiwan MND Posts NT$32.19B Five-Type Drone Tender

國防部軍備局 12/14 公告總額 321 億 9,381 萬元的 5 型無人機採購案：沉浸式 680 套、投彈式 414 套、中程自殺式 202 套、小型自殺式 293 套、濱海監偵型 710 套（合計 2,299 套），採公開招標最有利標、各型可分開決標，全機不得使用中國製造或中國廠牌零組件（[中央社](https://www.cna.com.tw/news/aipl/202612150046.aspx)）。另據經濟日報 12/14 報導，世紀民生（5314）拿下國防部 2 億 4,720 萬元行政用途無人機標案（國防部 12/8 決標、12/11 公告；[經濟日報](https://money.udn.com/money/story/5612/9938392)）。

拆成五型決標能讓廠商專注本行；我比較在意驗收時非紅查核會不會追到馬達磁鐵和電調 MOSFET，那會直接決定交期。

On Dec 14, Taiwan's MND Armaments Bureau posted a NT$32.19B tender for five drone types (2,299 sets total: 680 immersive, 414 drop, 202 medium loitering, 293 small loitering, 710 coastal recon) under open bidding with a full ban on Chinese-made or Chinese-brand parts ([CNA](https://www.cna.com.tw/news/aipl/202612150046.aspx)). Economic Daily News also reported on Dec 14 that Century (5314) won a NT$247.2M MND administrative drone contract (awarded Dec 8, posted Dec 11; [Economic Daily News](https://money.udn.com/money/story/5612/9938392)).

Splitting the tender into five lots keeps bids focused; the real schedule risk is how deep the non-China audit goes into magnets and ESC MOSFETs.

### 2. 台中「大肚山 AI 無人載具聯盟」成立，瞄準年產 20 萬架｜Taichung Launches Dadu Mountain Drone Alliance

和大（1536）集團主導的「大肚山 AI 無人載具聯盟」12/18 在台中成立，集結和大、高鋒（4510）、格斯（6940）、邦泰（8935）、華豐（2109）、翔宇動力、大辰科技與格棋化物半導體等八家廠商，訴求百分之百非紅供應鏈與年產 20 萬架目標；馬達初步規劃與富田（4590）合作，後續計畫申請 ISO 27001 與美國 Blue UAS 認證（[經濟日報](https://money.udn.com/money/story/5612/9947872)）。

車用加工與電池廠抱團帶來量產紀律，但 20 萬架目前是聯盟喊出的目標，離拿到 Blue UAS 和實單還有距離。

Led by Hota Industrial (1536), eight firms launched the Dadu Mountain AI Unmanned Vehicle Alliance in Taichung on Dec 18, targeting a 100% non-red supply chain and 200,000 units/year capacity, with motors planned alongside Fukuta (4590) and ISO 27001 / Blue UAS next ([Economic Daily News](https://money.udn.com/money/story/5612/9947872)).

Automotive and battery suppliers bring manufacturing discipline, though 200,000 units is an aspiration until Blue UAS clearance and firm orders arrive.

### 3. 美國國防部對 FAA Part 108 提異議；眾院通過 ROTOR Act｜Pentagon Objects to Part 108; House Passes ROTOR Act

據 DRONELIFE 轉述 POLITICO Pro 12/14 報導，美國國防部對 FAA 的 Part 108（BVLOS 超視距）最終規則提異議，可能拖進 2027 年；規則 7/10 送審、12/7 法定期限已過，截至 12/15 仍在 OIRA 審查，異議細節未公開（[DRONELIFE](https://dronelife.com/2026/12/15/pentagon-objections-could-push-final-bvlos-drone-rule-into-2027/)）。同週 12/16 眾院以 413 比 9 通過 ROTOR Act 送總統簽署，要求須廣播 ADS-B Out 空域的涵蓋航空器 2031 年底前加裝 ADS-B In 並縮小軍機豁免；報導指出這不是對 Part 107 小型無人機的 ADS-B 強制令（[DRONELIFE](https://dronelife.com/2026/12/17/rotor-act-drone-integration-aviation-safety/)）。

Part 108 卡關代表商用 BVLOS 短期還得靠逐案豁免，但軍機縮小 ADS-B 例外，長期對低空避讓反而是利多。

As reported via DRONELIFE citing POLITICO Pro on Dec 14, Pentagon objections could push the FAA's final Part 108 BVLOS rule into 2027; submitted July 10 and past its Dec 7 deadline, it remained at OIRA as of Dec 15 ([DRONELIFE](https://dronelife.com/2026/12/15/pentagon-objections-could-push-final-bvlos-drone-rule-into-2027/)). On Dec 16 the House passed the ROTOR Act 413–9, requiring ADS-B In by end-2031 in ADS-B Out airspace and narrowing military exemptions—not a Part 107 small-drone mandate ([DRONELIFE](https://dronelife.com/2026/12/17/rotor-act-drone-integration-aviation-safety/)).

Part 108 delays keep commercial BVLOS on waivers, while fewer military ADS-B exemptions should help low-altitude detect-and-avoid over time.

### 4. 美陸軍頒給 Dzyne 5 億美元反無人機 IDIQ，Drone Dominance 擴為八條線｜US Army Awards $500M Counter-Drone IDIQ to Dzyne; Drone Dominance Expands

美國陸軍 12/18 從 76 份報價中，把一份 5 億美元的商用反無人機固定價格 IDIQ 合約頒給 Ondas 旗下 Dzyne Technologies，合約期限至 2029/12/16，公告未揭露具體品項與數量（同一單位上週 12/11 才剛以同批報價頒給 D-Fend 2 億美元；[The Drone Front](https://dronefront.com/dzyne-commercial-drone-defenses-us/)）。另 12/17 報導，美方把 Drone Dominance 擴為八條產品線，與 FY2027 預算請求相關的預估中，反無人機占 49 億美元居首（預估非已簽約；[The Drone Front](https://dronefront.com/us-counter-drone-line/)）。

反無人機的資金體量已壓過攻擊無人機，射頻偵測與抗干擾通訊工程師的需求會跟著走高。

On Dec 18, the US Army awarded a $500M fixed-price commercial counter-UAS IDIQ through Dec 16, 2029 to Ondas subsidiary Dzyne Technologies from a 76-bid pool, without disclosing specific systems or quantities (following last week's Dec 11 $200M award to D-Fend from the same pool; [The Drone Front](https://dronefront.com/dzyne-commercial-drone-defenses-us/)). A Dec 17 report added that Drone Dominance expanded to eight lines led by $4.9B in FY2027 budget-request estimates for counter-UAS, not signed contracts ([The Drone Front](https://dronefront.com/us-counter-drone-line/)).

Counter-UAS funding now outweighs attack drones, lifting demand for RF detection and jam-resistant link engineers.

### 5. Amazon 簽約 Zipline 並申請費城跨州配送｜Amazon Signs Zipline and Files for Philadelphia Delivery

Amazon 12/18 宣布與 Zipline 簽約，2027 年起由 Zipline 以自家 FAA Part 135 認證支援 Amazon Now 30 分鐘配送，Prime Air 則續飛大型據點（目前在 14 州營運），雙方皆參與 UTM 協調（[About Amazon](https://www.aboutamazon.com/news/company-news/amazon-zipline-drone-delivery-agreement)）。12/19 賓州公報刊登環保局公告，Prime Air 申請從紐澤西 West Deptford 每天 6:00–22:30 飛入費城；MK30 起飛重 83.2 磅、載重 5 磅、半徑 7.5 英里、離地約 13 英尺投遞，意見徵求至 2027/1/4（[Pennsylvania Bulletin](https://www.pacodeandbulletin.gov/Display/pabull?file=/secure/pabulletin/data/vol56/56-51/1864.html)）。

Amazon 把小型快送據點交給 Zipline，說明不同場地適合不同構型；MK30 83.2 磅載 5 磅、載重比約 6%，看得出冗餘和電池有多重。

On Dec 18 Amazon signed Zipline to fly 30-minute Amazon Now deliveries starting in 2027 under Zipline's Part 135 certificate, while Prime Air continues from larger hubs across 14 states ([About Amazon](https://www.aboutamazon.com/news/company-news/amazon-zipline-drone-delivery-agreement)). On Dec 19 Pennsylvania published a DEP notice for Prime Air flights from West Deptford, NJ into Philadelphia (6:00–22:30; MK30 at 83.2 lb MTOW, 5 lb payload, 7.5-mile radius, 13 ft release; comments through Jan 4, 2027; [Pennsylvania Bulletin](https://www.pacodeandbulletin.gov/Display/pabull?file=/secure/pabulletin/data/vol56/56-51/1864.html)).

Pairing Zipline with Prime Air reflects different hub footprints; the MK30's 5 lb payload on an 83.2 lb frame (~6%) shows how much mass goes to redundancy and batteries.

### 本週短訊｜Briefs

- **12/18 美國本土新設馬達與 ESC 產線：** Choctaw Global 與 CR Systems 合作，預計 2027 年在奧克拉荷馬州 Hugo 廠房量產無人機馬達與專用 ESC，前三年估創造最多 135 個職缺（[The Journal Record](https://journalrecord.com/2026/12/18/choctaw-global-cr-systems-drone-manufacturing-hugo/)）。｜**Dec 18, US motor/ESC plant:** Choctaw Global and CR Systems plan drone motor and ESC manufacturing in Hugo, Oklahoma in 2027 (up to 135 jobs).
- **12/19 台灣軍方與中科院定調動力「高低配」：** 高速打擊機規劃用自製 PSD-250 微型渦輪噴射引擎，中低階長滯空導入 461c.c. 四缸二行程引擎，前線維持電動機（[自由軍武頻道](https://def.ltn.com.tw/article/breakingnews/5677907)）。｜**Dec 19, Taiwan propulsion tiers:** Liberty Times reports NCSIST's PSD-250 micro-turbojet for high-speed strike, a 461 cc two-stroke for mid-tier endurance, and electric for frontline drones.
- **12/18 雷虎法說會：** 美國 DDP 第一階段 1,520 架、約 800 萬美元已完成交貨並收款；嘉義大埔美 7,000 坪新廠預計 2027 年 1 月啟用（[鏈新聞 ABMedia](https://abmedia.io/thunder-tiger-2026-dec-investor-meeting)）。｜**Dec 18, Thunder Tiger:** Reported full delivery and payment on its 1,520-unit (~$8M) US DDP Phase 1 order; its Chiayi plant is slated to open in Jan 2027.
- **12/18 台船與 HavocAI 高雄外海展演：** 12/16 公開合作無人艇「鎧戈（KaiKoa）」，展示自主避碰、多任務指派與群控（[中央社](https://www.cna.com.tw/news/afe/202612180186.aspx)）。｜**Dec 18, CSBC & HavocAI:** Demonstrated autonomous USV swarming and unveiled KaiKoa off Kaohsiung on Dec 16.

---

## 下週可能發展｜What to Watch Next Week

- **ROTOR Act 等白宮簽署。** 眾院 12/16 以 413 比 9 通過後送交總統，關注簽署與 FAA 後續配套（[DRONELIFE](https://dronelife.com/2026/12/17/rotor-act-drone-integration-aviation-safety/)）。｜**ROTOR Act:** awaits presidential signature after the 413–9 House vote.
- **FAA Part 108 仍卡在 OIRA。** 12/7 期限已過且傳國防部異議，看年底前是否放行或跨進 2027 年（[DRONELIFE](https://dronelife.com/2026/12/15/pentagon-objections-could-push-final-bvlos-drone-rule-into-2027/)）。｜**FAA Part 108:** still under OIRA review after missing Dec 7; watch for year-end movement.
- **1/4 費城 Amazon Prime Air 公告截止。** 賓州環保局公眾意見收件至 2027 年 1 月 4 日（[Pennsylvania Bulletin](https://www.pacodeandbulletin.gov/Display/pabull?file=/secure/pabulletin/data/vol56/56-51/1864.html)）。｜**Jan 4:** Pennsylvania DEP public comment window on Prime Air closes.
- **1 月初供應鏈節點。** 雷虎嘉義新廠預計 1 月啟用，美國 ASDA 相關元件規則 1/7 生效，中國稀土措施暫停至 1/10（[鏈新聞 ABMedia](https://abmedia.io/thunder-tiger-2026-dec-investor-meeting)、[Federal Register](https://www.federalregister.gov/documents/2026/12/08/2026-24845/american-security-drone-act-of-2023-unmanned-aircraft-system-uas-list-of-associated-elements)、[商務部](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)）。｜**Early Jan:** Thunder Tiger's Chiayi plant opens, the US ASDA rule takes effect Jan 7, and China's rare-earth pause runs to Jan 10.

---

**ChaoWei｜無人機工程師｜Drone Engineer**

履歷｜Resume：[cwliao.com](https://cwliao.com)

連載頁｜Series：[無人機開發 52 週｜Drone Dev in 52 Weeks](__BASE__series/drone/index.html)
