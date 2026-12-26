---
title: "ESC 原理：從 PWM 到 DShot，油門訊號怎麼變成馬達轉速"
titleEn: "ESC Basics: From PWM to DShot, How a Throttle Signal Becomes Motor Speed"
date: "2026-12-26"
slug: drone-esc-basics-pwm-oneshot-dshot-protocols
series: drone
draft: false
tags: ["無人機開發 52 週", "電子調速器", "ESC", "DShot", "PWM", "六步換相"]
excerpt: "ESC 原理：拆解三相橋、六步換相與死區，比較 PWM、OneShot 與 DShot 的訊號長度與更新率，並說明選型與零件來源查核。附本週新聞。"
excerptEn: "ESC basics for drones: how the three-phase bridge and six-step commutation spin a motor, how PWM, OneShot and DShot compare, and how to choose a protocol."
coverImage: "__BASE__assets/images/drone/w52-dshot-frame.png"
---

**摘要：** 電調（ESC）是飛控和馬達之間的那一層，它收一個油門數字，把電池的直流電切成三相，讓馬達照那個轉速轉。這篇先講它裡面在做什麼：六顆 MOSFET 的三相橋、六步換相、死區；再講油門訊號的演進，從毫秒級脈衝的 PWM，到 OneShot、Multishot，最後是 16 位元的 DShot 框架，包括 CRC 怎麼算、各速度的訊號長度和更新率。最後是怎麼選協定，以及採購電調時該問零件來源的哪些問題。後半是本週無人機新聞與下週看點。

**Summary:** The ESC sits between the flight controller and the motor: it takes a throttle number and chops battery DC into three phases so the motor turns at that speed. This post starts inside the ESC: the three-phase bridge of six MOSFETs, six-step commutation and dead time. It then follows the throttle signal from millisecond-wide PWM pulses through OneShot and Multishot to the 16-bit DShot frame, including how the CRC works and how long each speed's frame is. It ends with how to choose a protocol and which component-origin questions to ask when buying an ESC. The second half covers this week's drone news and what to watch next.

---

## 開場：測完推力曲線，油門訊號要怎麼送進去｜Opening: Getting the Throttle Signal to the Motor

[上一篇談推力台](__BASE__2026/12/drone-thrust-stand-testing-motor-data-error-budget.html)時，我說測推力曲線要用實際飛行的電調設定和電調額定的 PWM 範圍。那時我把電調當成黑盒子：進去一個油門百分比，出來一個推力。這一篇把盒子打開。

這篇把電調分成兩半來講：內側，一個微控制器怎麼用六顆 MOSFET 把直流電變成讓馬達轉的三相電；外側，飛控怎麼用一條訊號線告訴它要多少油門。讀完你會知道 PWM、OneShot、DShot 之間差在哪裡、為什麼數位協定不用校正，也能算出每種協定一秒最多能更新幾次。

The [thrust stand post](__BASE__2026/12/drone-thrust-stand-testing-motor-data-error-budget.html) said to measure the thrust curve with the ESC settings you actually fly and the ESC's rated PWM range. I treated the ESC as a black box there: a throttle percentage goes in, thrust comes out. This post opens the box.

I'll split the ESC in two. Inside, how a microcontroller uses six MOSFETs to turn DC into the three-phase power that spins the motor. Outside, how the flight controller tells it how much throttle over one signal wire. By the end you'll know how PWM, OneShot and DShot differ, why digital protocols need no calibration, and how to work out how often each can update per second.

---

## 1. 電調裡面：三相橋和六步換相｜Inside the ESC: Three-Phase Bridge and Six-Step Commutation

STMicroelectronics 的應用筆記把典型的無刷馬達驅動寫成「微控制器控制的三相逆變器」：馬達看起來像三個在中心點連在一起的線圈，六顆電晶體組成的橋，可以把每一個馬達端子接到正電源、負電源，或是讓它懸空；高頻 PWM 切換讓端子的平均電壓落在零到滿電壓之間任何一點（[STMicroelectronics AN4220](https://www.st.com/resource/en/application_note/an4220-sensorless-sixstep-bldc-commutation-stmicroelectronics.pdf)）。

六步換相的做法是，每個時間點只通電兩個端子，第三個端子懸空。同一份筆記說，把一圈電氣週期切成 60 電氣度的區間，每個區間換一組通電的組合。沒有霍爾感測器的馬達，驅動器要靠懸空那一相的反電動勢（back-EMF）判斷轉子位置：看它什麼時候過零。我的判斷是，無人機用的馬達幾乎都是這種。筆記寫到，偵測到的過零點比理想的換相時刻早 30 度，所以換相要延後半個步長（zero crossing 到 zero crossing 的時間的一半）；高轉速時，電流會落後反電動勢，許多驅動器會減少這個延遲，等於提前換相，最多可以提前 30 度（同一份筆記）。這個「提前角」就是電調設定裡的 timing。

STMicroelectronics' application note describes a typical brushless drive as a microcontroller-controlled three-phase inverter. The motor looks like three coils joined at a center point, and a bridge of six transistors can connect each motor terminal to the positive rail, the negative rail, or leave it open; high-frequency PWM sets the average terminal voltage anywhere between zero and full bus voltage ([STMicroelectronics AN4220](https://www.st.com/resource/en/application_note/an4220-sensorless-sixstep-bldc-commutation-stmicroelectronics.pdf)).

In six-step commutation only two terminals are energized at a time while the third floats. The note divides one electrical cycle into 60-degree intervals and changes the energized pair at each. A motor without Hall sensors makes the drive read rotor position from the floating phase's back-EMF: it watches for the zero crossing. In my judgment, almost every drone motor is this kind. The note says the sensed crossing leads the ideal commutation point by 30 degrees, so commutation is delayed by half a step time (half the time between zero crossings); at high speed the current lags the back-EMF, and many drives shorten that delay, which amounts to advancing commutation by up to 30 degrees (same note). That advance is the "timing" setting you see in ESC configurators.

---

## 2. 死區和 PWM 頻率：MOSFET 的兩個代價｜Dead Time and PWM Frequency: Two Costs of the MOSFET

AM32（一套開源電調韌體）的文件把死區（deadtime）講得很清楚：每一相有一顆接電池的高側 FET 和一顆接地的低側 FET，兩顆不能同時導通，否則等於把電池正負極短路，通常會燒掉；開關需要時間，所以切換時要等一小段時間，這段等待就是死區。死區期間馬達沒有供電、不產生扭力，所以 PWM 頻率越高，沒有扭力的時間占比越高；文件說這是有些四軸在高 PWM 頻率下低油門表現較差的原因（[AM32 Wiki：Deadtime](https://wiki.am32.ca/general/Deadtime.html)）。

下面是一組**示範計算，不是實測**。AM32 的 EEPROM 格式文件寫預設 PWM 頻率是 24 kHz（[AM32 Wiki：Open ESC EEPROM Format](https://wiki.am32.ca/development/Open-ESC-EEPROM-Format.html)）。AM32 文件舉的例子是死區設定 40 單位，等於 832 ns（每單位 20.8 ns；實際值依每款電調的目標設定而不同）。24 kHz 的週期是 41.7 µs，每個週期有一次由高到低、一次由低到高的切換，各插入一次死區，合計 2 × 832 ns ≈ 1.66 µs，約占週期的 4.0%。

MOSFET 的另一個代價是導通電阻。**示範計算：** 假設每顆 MOSFET 的導通電阻 R_DS(on) 是 2 mΩ（這是假設，不是任何一款電調的資料），電流 30 A，電流同時經過一顆高側和一顆低側，導通損耗是 I² × R = 30² × 0.004 = 3.6 W。電阻少一半，損耗少一半。這就是為什麼大電流電調的規格表，MOSFET 的型號會是重點。

AM32's documentation (an open-source ESC firmware) explains dead time clearly: each phase has a high-side FET to the battery and a low-side FET to ground; they must never conduct together or they short the battery and usually destroy themselves; switching takes time, so a short wait is inserted between turning one off and the other on, and that wait is the dead time. During dead time the motor isn't driven and can't make torque, so higher PWM frequency means a larger share of time without torque, which the docs give as the reason some quads deliver less at low throttle with high PWM frequency ([AM32 Wiki: Deadtime](https://wiki.am32.ca/general/Deadtime.html)).

Here is a **demo calculation, not a measurement**. AM32's EEPROM format page lists the default PWM frequency as 24 kHz ([AM32 Wiki: Open ESC EEPROM Format](https://wiki.am32.ca/development/Open-ESC-EEPROM-Format.html)). The AM32 docs give an example dead time setting of 40 units, equal to 832 ns (20.8 ns per unit; real values depend on each ESC's target configuration). A 24 kHz period is 41.7 µs, with one high-to-low and one low-to-high transition per period, each with a dead time, so 2 × 832 ns ≈ 1.66 µs, about 4.0% of the period.

The MOSFET's other cost is on-resistance. **Demo calculation:** assume each MOSFET has R_DS(on) of 2 mΩ (an assumption, not data for any real ESC) and the current is 30 A through one high-side and one low-side device: conduction loss is I² × R = 30² × 0.004 = 3.6 W. Halve the resistance and you halve the loss. That's why the MOSFET part number matters on a high-current ESC's spec sheet.

![三相橋、MOSFET 兩個代價（死區與導通損耗）與電調選型清單｜Three-phase bridge, MOSFET dead-time and conduction-loss costs, and ESC selection checklist](__BASE__assets/images/drone/w52-esc-architecture.png)

---

## 3. 類比訊號：PWM、OneShot 和 Multishot｜Analog Signals: PWM, OneShot and Multishot

ArduPilot 的文件這樣寫傳統的 PWM 電調：週期性的輸入脈衝，寬度通常在 1000 到 2000 微秒之間，對應零到全油門；脈衝的頻率通常在 50 到 490 Hz，預設是 490 Hz（[ArduPilot：PWM, OneShot and OneShot125 ESCs](https://ardupilot.org/copter/docs/common-brushless-escs.html)）。脈衝最長 2 ms，所以一個脈衝送完至少要 2 ms，更新率上限大約 500 Hz（這是我的推算；Oscar Liang 的比較表也把 PWM 的最低更新率列為 0.5 kHz，[Oscar Liang：ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)）。

OneShot125 是把脈衝寬度除以 8：125 到 250 微秒，讓脈衝送得更快（[ArduPilot：PWM, OneShot and OneShot125 ESCs](https://ardupilot.org/copter/docs/common-brushless-escs.html)）。Oscar Liang 的表接著列出 OneShot42（42–84 µs）和 Multishot（5–25 µs），Multishot 的更新率可以到約 40 kHz；他也寫到，這些協定的設計是為了和飛控的 PID 迴圈同步，減少抖動和延遲（同一篇）。

類比協定共通的問題是：脈衝寬度是用電調自己的時鐘量的。ArduPilot 的校正文件說，大多數電調需要校正，才知道飛控會送的最小和最大 PWM 值；校正的做法是油門推到最大、接上電池、等提示音、再拉到最小（[ArduPilot：ESC Calibration](https://ardupilot.org/copter/docs/esc-calibration.html)）。同一份文件說，用 DShot 這類數位協定或 CAN 電調的話，不用校正。

ArduPilot's docs describe the traditional PWM ESC like this: a periodic input pulse typically between 1000 and 2000 microseconds for zero to full power, at a frame rate usually between 50 and 490 Hz, default 490 Hz ([ArduPilot: PWM, OneShot and OneShot125 ESCs](https://ardupilot.org/copter/docs/common-brushless-escs.html)). A pulse can be 2 ms long, so a frame takes at least 2 ms and the update rate tops out around 500 Hz (my own arithmetic; Oscar Liang's comparison table also lists PWM's lowest update rate as 0.5 kHz, [Oscar Liang: ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)).

OneShot125 divides the pulse width by 8, to 125–250 microseconds, so pulses go out faster ([ArduPilot: PWM, OneShot and OneShot125 ESCs](https://ardupilot.org/copter/docs/common-brushless-escs.html)). Oscar Liang's table goes on to list OneShot42 (42–84 µs) and Multishot (5–25 µs), with Multishot updating up to about 40 kHz; he also notes these protocols were designed to sync with the flight controller's PID loop to cut jitter and delay (same article).

What all analog protocols share is that the pulse width is measured with the ESC's own clock. ArduPilot's calibration page says most ESCs need calibrating so they know the minimum and maximum PWM the flight controller will send; you push throttle to maximum, connect the battery, wait for the tones, then pull throttle to minimum ([ArduPilot: ESC Calibration](https://ardupilot.org/copter/docs/esc-calibration.html)). The same page says that with a digital protocol such as DShot, or with CAN ESCs, you don't need to calibrate.

---

## 4. DShot：16 位元框架｜DShot: The 16-Bit Frame

DShot 是數位協定，框架固定 16 位元：11 位元油門、1 位元遙測請求、4 位元 CRC（[Brushless Whoop：DSHOT - the missing Handbook](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。11 位元有 2048 個值：0 保留給解除武裝，1 到 47 是特殊命令，剩下 48 到 2047，共 2000 級，才是油門（同一篇）。

CRC 算的是前 12 位元（油門加遙測位元）：`crc = (value ^ (value >> 4) ^ (value >> 8)) & 0x0F`。**示範計算：** 油門值 1046（約半油門）、遙測位元為 0，12 位元是 100000101100，CRC 是 0110，整個框架就是 1000001011000110（這個例子來自上面那篇，我照公式重算過一遍，結果一致）。接收端自己算一次 CRC，不對就丟掉；這是 PWM 沒有的錯誤檢查。

位元怎麼分：每個位元的長度固定，靠高電位的時間長短分 1 和 0，1 的高電位時間是 0 的兩倍。所以一個框架的長度永遠是 16 個位元時間，跟油門大小無關（[Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。下表是那篇文章列的各速度時間：

| 協定｜Protocol | 位元率｜Bitrate | 位元時間｜Bit time | 框架時間｜Frame time | 框架速率上限｜Max frame rate |
|---|---|---|---|---|
| DShot150 | 150 kbit/s | 6.67 µs | 106.72 µs | 約 9.4 kHz |
| DShot300 | 300 kbit/s | 3.33 µs | 53.28 µs | 約 18.8 kHz |
| DShot600 | 600 kbit/s | 1.67 µs | 26.72 µs | 約 37.5 kHz |
| DShot1200 | 1200 kbit/s | 0.83 µs | 13.28 µs | 約 75 kHz |

最後一欄是我拿框架時間的倒數算的**示範計算**，是框架一個接一個送的理論上限，實際飛控不會這樣送。ArduPilot 預設每次 IMU 有新樣本、以及固定每 1 kHz 送一次 DShot；在標準 400 Hz 主迴圈的 Copter 上，大約是 1.4 kHz；文件不建議低於 1 kHz，因為有 BLHeli32 偶爾漏框架的回報（[ArduPilot：DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)）。

數位協定的代價是固定長度：Multishot 在全油門時框架最長 25 µs，仍然比框架固定 53.28 µs 的 DShot300 快兩倍以上（[Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。但 Oscar Liang 寫道，DShot 各速度之間的延遲差是微秒等級，影響可以忽略；一台 5 英寸四軸的馬達轉速要改變，大約需要 20 到 50 ms（[Oscar Liang：ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)）。這是他的說法，我沒有自己量過，只當參考。

DShot is digital, with a fixed 16-bit frame: 11 bits of throttle, 1 telemetry-request bit and a 4-bit CRC ([Brushless Whoop: DSHOT - the missing Handbook](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)). Eleven bits give 2048 values: 0 is reserved for disarmed, 1 to 47 are special commands, and 48 to 2047, 2000 steps, are the actual throttle (same article).

The CRC covers the first 12 bits (throttle plus telemetry bit): `crc = (value ^ (value >> 4) ^ (value >> 8)) & 0x0F`. **Demo calculation:** throttle 1046 (about half throttle) with the telemetry bit 0 gives the 12 bits 100000101100, a CRC of 0110, and the full frame 1000001011000110 (the example comes from that article; I reran the formula and got the same result). The receiver computes the CRC itself and drops the frame if it doesn't match, an error check PWM doesn't have.

How bits are told apart: every bit has a fixed length, and a 1 is distinguished from a 0 by how long the line stays high, with the high time of a 1 being twice that of a 0. So a frame is always exactly 16 bit-times long, whatever the throttle ([Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)). The table above lists the timings from that article.

The last column is my own **demo calculation**, the reciprocal of the frame time: a theoretical ceiling for frames sent back to back, not how a flight controller really sends them. ArduPilot by default outputs a DShot frame whenever a new IMU sample is ready and at a fixed 1 kHz interval, which works out to about 1.4 kHz on a copter with the standard 400 Hz main loop; the docs advise against going below 1 kHz because of reports of BLHeli32 occasionally missing frames ([ArduPilot: DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)).

The price of a digital protocol is a fixed length: Multishot's frame is at most 25 µs at full throttle, still more than twice as fast as DShot300's constant 53.28 µs ([Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)). But Oscar Liang writes that the latency differences between DShot speeds are microseconds and negligible, and that a 5-inch quad's motors need roughly 20 to 50 ms to change rpm ([Oscar Liang: ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)). That's his claim and I haven't measured it, so I treat it as a reference only.


<figure class="diagram">
<svg viewBox="0 0 760 372" width="100%" role="img" aria-label="Throttle signal lengths from PWM to Multishot and the 16-bit DShot frame">
<g font-family="Inter,Noto Sans TC,sans-serif" font-size="10" fill="#3e3a35">
<rect x="1" y="1" width="758" height="370" rx="4" fill="#faf8f3" stroke="#ccc4b7"/>
<text x="20" y="26" font-size="14" font-weight="600" fill="#221f1c">油門訊號的長度：PWM、OneShot、Multishot 與 DShot 框架｜Throttle Signal Lengths and the DShot Frame</text>
<text x="20" y="50" font-size="11.5" font-weight="600" fill="#2c4ea3">A. 類比脈衝：零到全油門的脈衝寬度（同一比例，2000 µs = 680 px）</text>
<g font-size="10">
<text x="112" y="74" text-anchor="end" font-weight="600" fill="#221f1c">PWM</text>
<rect x="120" y="64" width="340" height="13" fill="#2c4ea3" fill-opacity=".15" stroke="#2c4ea3"/>
<rect x="460" y="64" width="340" height="13" fill="#2c4ea3" fill-opacity=".45" stroke="#2c4ea3"/>
<text x="290" y="74" text-anchor="middle" font-size="9">1000 µs</text>
<text x="630" y="74" text-anchor="middle" font-size="9">→ 2000 µs</text>
<text x="112" y="98" text-anchor="end" font-weight="600" fill="#221f1c">OneShot125</text>
<rect x="120" y="88" width="42.5" height="13" fill="#2a6f6b" fill-opacity=".15" stroke="#2a6f6b"/>
<rect x="162.5" y="88" width="42.5" height="13" fill="#2a6f6b" fill-opacity=".45" stroke="#2a6f6b"/>
<text x="212" y="98" font-size="9.5">125–250 µs（PWM 的 1/8）</text>
<text x="112" y="122" text-anchor="end" font-weight="600" fill="#221f1c">OneShot42</text>
<rect x="120" y="112" width="14.3" height="13" fill="#b5651d" fill-opacity=".15" stroke="#b5651d"/>
<rect x="134.3" y="112" width="14.3" height="13" fill="#b5651d" fill-opacity=".45" stroke="#b5651d"/>
<text x="156" y="122" font-size="9.5">42–84 µs</text>
<text x="112" y="146" text-anchor="end" font-weight="600" fill="#221f1c">Multishot</text>
<rect x="120" y="136" width="6.8" height="13" fill="#a83c32" fill-opacity=".45" stroke="#a83c32"/>
<text x="132" y="146" font-size="9.5">5–25 µs，更新率可到約 40 kHz</text>
</g>
<line x1="20" y1="160" x2="740" y2="160" stroke="#ccc4b7"/>
<text x="20" y="182" font-size="11.5" font-weight="600" fill="#2c4ea3">B. DShot：固定 16 位元框架｜DShot: fixed 16-bit frame</text>
<rect x="20" y="192" width="495" height="26" fill="#2c4ea3" fill-opacity=".12" stroke="#2c4ea3"/>
<rect x="515" y="192" width="45" height="26" fill="#b5651d" fill-opacity=".25" stroke="#b5651d"/>
<rect x="560" y="192" width="180" height="26" fill="#2a6f6b" fill-opacity=".18" stroke="#2a6f6b"/>
<g font-size="10" text-anchor="middle" font-weight="600" fill="#221f1c">
<text x="272" y="209">油門 11 位元｜Throttle 11 bits</text>
<text x="537.5" y="209">T</text>
<text x="650" y="209">CRC 4 位元｜4 bits</text>
</g>
<g font-size="9" fill="#736d65">
<text x="20" y="232">0 = 解除武裝｜disarmed</text>
<text x="150" y="232">1–47 = 特殊命令｜special commands</text>
<text x="330" y="232">48–2047 = 油門，共 2000 級｜throttle, 2000 steps</text>
<text x="560" y="232">T = 遙測請求位元｜telemetry request</text>
</g>
<text x="20" y="252" font-size="9.5">CRC 算前 12 位元（油門 + T）：crc = (value ^ (value &gt;&gt; 4) ^ (value &gt;&gt; 8)) &amp; 0x0F</text>
<text x="20" y="270" font-size="9.5" font-weight="600" fill="#221f1c">示範框架｜Demo frame：油門 1046、T = 0</text>
<g font-family="DejaVu Sans Mono,monospace" font-size="11" text-anchor="middle" fill="#221f1c">
<rect x="20" y="278" width="297" height="22" fill="#2c4ea3" fill-opacity=".12" stroke="#2c4ea3"/>
<text x="168.5" y="293">1 0 0 0 0 0 1 0 1 1 0</text>
<rect x="317" y="278" width="27" height="22" fill="#b5651d" fill-opacity=".25" stroke="#b5651d"/>
<text x="330.5" y="293">0</text>
<rect x="344" y="278" width="108" height="22" fill="#2a6f6b" fill-opacity=".18" stroke="#2a6f6b"/>
<text x="398" y="293">0 1 1 0</text>
</g>
<g font-size="9.5">
<text x="470" y="292">框架長度固定 16 個位元時間，跟油門大小無關</text>
<text x="470" y="305" fill="#736d65">Frame is always 16 bit-times, whatever the throttle</text>
</g>
<text x="20" y="326" font-size="9.5">框架時間｜Frame time：DShot150 106.72 µs · DShot300 53.28 µs · DShot600 26.72 µs · DShot1200 13.28 µs</text>
<text x="20" y="342" font-size="9.5" fill="#736d65">位元靠高電位時間分 1 和 0，1 的高電位是 0 的兩倍｜A 1 stays high twice as long as a 0 within a fixed bit time</text>
<text x="20" y="360" font-size="9.5" fill="#736d65">類比：脈衝寬度由電調時鐘量測，需校正｜Analog: timed by ESC clock, calibration needed　·　DShot：數字 + CRC，免校正｜number + CRC, no calibration</text>
</g>
</svg>
<figcaption>油門訊號從 PWM 到 DShot 的長度比較，以及 DShot 16 位元框架與示範框架（<a href="https://ardupilot.org/copter/docs/common-brushless-escs.html">ArduPilot</a>、<a href="https://oscarliang.com/esc-firmware-protocols/">Oscar Liang</a>、<a href="https://brushlesswhoop.com/dshot-and-bidirectional-dshot/">Brushless Whoop</a>）。｜Throttle signal lengths from PWM to DShot, and the 16-bit DShot frame with a demo frame (same sources).</figcaption>
</figure>

![DShot 16 位元框架（11 位元油門、1 位元遙測、4 位元 CRC）與類比／數位油門協定速度對照｜DShot 16-bit frame layout and analog vs. digital throttle protocol timing comparison](__BASE__assets/images/drone/w52-dshot-frame.png)

---

## 5. 為什麼數位協定不用校正｜Why Digital Protocols Need No Calibration

ArduPilot 的 DShot 文件列出三個好處：送給電調的值有校驗碼保護；電調和飛控的時鐘差異不會影響飛行表現；不需要校正電調（[ArduPilot：DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)）。Brushless Whoop 把同樣的意思換個說法：數位協定有錯誤檢查、2000 級的油門解析度、沒有振盪器漂移所以不用校正，還可以在一條線上雙向通訊（[Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。

前面推力台那篇有個前提：油門對推力曲線是用 PWM 範圍量的。ArduPilot 的 DShot 文件說，輸出設成 DShot 時，`SERVOx_MIN/MAX/TRIM` 一律被忽略，輸出範圍固定是 1000–2000，不需要校正步驟；文件也警告，在數位和類比輸出之間切換又沒有重新校正，可能出現沒有指令的馬達輸出（[ArduPilot：DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)）。換協定之後，我會把推力曲線重新量一遍。（最後一句是我的做法，不是文件要求。）

ArduPilot's DShot page lists three advantages: values sent to the ESC are checksum-protected; clock differences between ESC and autopilot don't affect flight; and ESC calibration isn't required ([ArduPilot: DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)). Brushless Whoop says the same in other words: error checking, 2000 steps of throttle resolution, no oscillator drift and so no calibration, plus two-way communication on one wire ([Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)).

The thrust stand post assumed a throttle-to-thrust curve measured over a PWM range. ArduPilot's DShot page says that when an output is set to DShot, `SERVOx_MIN/MAX/TRIM` are always ignored and the output range is fixed at 1000–2000, with no calibration step; it also warns that switching between digital and analog outputs without recalibrating can cause uncommanded motor output ([ArduPilot: DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)). After changing protocol I'd remeasure the thrust curve. (That last sentence is my own habit, not a requirement in the docs.)

---

## 6. 怎麼選速度和注意事項｜Choosing a Speed and What to Watch

韌體也要一起看。Oscar Liang 的整理把電調韌體排成一張表：BLHeli_S 是 8 位元、2016 年；BLHeli_32 是 32 位元、2017 年，不開源；AM32 是 32 位元、開源，還在開發；Bluejay 跑在 BLHeli_S 用的 8 位元硬體上，讓它也能用雙向 DShot（[Oscar Liang：ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)）。Brushless Whoop 補了一點：DShot 在所有 BLHeli_S、BLHeli_32 和 KISS 電調上都支援，電調會自己偵測收到哪種協定，不用另外設定；Bluejay 只支援 DShot，不支援類比協定（[Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。電調收到 DShot 之後，通常要先收到一段時間的 0 命令才會進入接受油門的狀態，Bluejay 的例子是 300 ms，其他韌體的做法可能不同（同一篇）。這一點在做開機流程時要留意。

ArduPilot 的建議：`MOT_PWM_TYPE` 選 DShot600 適合大多數機型，因為它被測試得最多；大型機、訊號線很長的話選 DShot150，因為較低的鮑率比較不容易受線上的雜訊干擾；較高的速度（DShot600、DShot1200）比較容易受雜訊影響，但占用 DMA 通道的時間比較短（[ArduPilot：DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)）。Betaflight 一側，Oscar Liang 整理的建議是：2K 的 PID 迴圈用 DShot150、4K 用 DShot300、8K 用 DShot600（[Oscar Liang：ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)）。

ArduPilot 文件還有幾個要記的限制：只在確定支援 DShot 的電調上試，否則結果不可預測；用 IOMCU 輔助處理器的飛控（Pixhawk、Cube 之類），DShot 要接 AUX 輸出，不能接 MAIN；共用同一個計時器的輸出必須是同一種協定，不能一組裡有的跑 DShot、有的跑一般 PWM（同一份文件）。我自己的習慣是動手接線之前，先查飛控硬體文件的計時器分組。

另外，DShot 的 0 到 47 是保留的特殊命令，包括蜂鳴、馬達轉向、儲存設定等，有些要連續送 6 次電調才會執行；在馬達停止時才會執行（[Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)）。ArduPilot 目前支援的是常見的那一組命令，其他組可能不相容，文件要求在確認動作正確前先拆掉槳（[ArduPilot：DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)）。

Firmware matters too. Oscar Liang's overview tabulates ESC firmware: BLHeli_S is 8-bit, 2016; BLHeli_32 is 32-bit, 2017, and not open source; AM32 is 32-bit, open source and still in development; Bluejay runs on the same 8-bit hardware as BLHeli_S and gives it bidirectional DShot ([Oscar Liang: ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)). Brushless Whoop adds that DShot is supported on all BLHeli_S, BLHeli_32 and KISS ESCs, that the ESC detects the protocol by itself with no setting needed, and that Bluejay supports only DShot, no analog protocols ([Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)). After receiving DShot, the ESC usually expects a stretch of 0 commands before it accepts throttle; Bluejay's example is 300 ms, and other firmware may differ (same article). Keep that in mind when you build the startup sequence.

On ArduPilot's advice, `MOT_PWM_TYPE` set to DShot600 suits most vehicles because it has had the most testing; for large aircraft with long signal leads choose DShot150, since lower baud rates are less susceptible to cable noise; higher speeds (DShot600, DShot1200) are more noise-sensitive but tie up the DMA channel for less time ([ArduPilot: DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)). On the Betaflight side, Oscar Liang's summary is DShot150 for a 2K PID loop, DShot300 for 4K and DShot600 for 8K ([Oscar Liang: ESC Firmware and Protocols](https://oscarliang.com/esc-firmware-protocols/)).

A few more ArduPilot limits to remember: only try DShot on ESCs known to support it, or results are unpredictable; on autopilots with an IOMCU coprocessor (Pixhawk, Cube and similar), DShot goes on the AUX outputs, not MAIN; and outputs sharing a timer must run the same protocol, so a group can't mix DShot and plain PWM (same page). My habit is to check the autopilot's hardware docs for its timer groups before touching a wire.

Also, DShot values 0 to 47 are reserved special commands, covering beeps, motor direction, saving settings and so on; some must be sent six times before the ESC acts, and they only run while the motors are stopped ([Brushless Whoop](https://brushlesswhoop.com/dshot-and-bidirectional-dshot/)). ArduPilot supports the commonly used command set; others may not be compatible, and the docs say to remove the props until correct operation is verified ([ArduPilot: DShot ESCs](https://ardupilot.org/copter/docs/common-dshot-escs.html)).

---

## 7. 採購電調時：零件來源要問什麼｜Buying an ESC: Component-Origin Questions

電調本體其實只有三類關鍵零件：做開關的 MOSFET（加上驅動它的閘極驅動器）、跑韌體的微控制器、還有被動元件和電路板。台灣已經有廠商把電調當成「非中國供應鏈」的產品在賣，但說法要分開看。

Sunrise Taiwan 的 ZST-ESC65A-4in1-S2 頁面寫：連被動元件在內，設計、製造、封裝全在台灣；用 AM32 韌體；單通道連續 65 A、10 秒的峰值 80 A；3S 到 8S；支援 PWM、DShot300、DShot600；公司稱符合 NDAA（[Sunrise Taiwan](https://www.sunrisetaiwan.com.tw/zst-esc65a-4in1-s2-designed-manufactured-sealed-entirely-in-taiwan)）。Taiphoon 的 Morakot 4-in-1 電調頁面寫，公司稱產品符合 FY2020 NDAA 第 848 條、FY2023 NDAA 第 817 條，以及 FY2024 NDAA／American Security Drone Act；所有零件的採購和原產國資訊要簽保密協議才提供（[Taiphoon](https://taiphoon.com.tw/morakot-4in1-esc)）。

這兩段都是廠商自己的說法。我讀到的這兩個頁面，也都沒有寫 MOSFET 是哪一家的。所以我的判斷是：如果你的案子需要可信任的供應鏈，一句「NDAA 相容」不夠，要把 MOSFET、閘極驅動器、微控制器各自的型號和原產地，白紙黑字拿到手。這一段只講怎麼問，沒有替哪一家背書。

An ESC really has three kinds of key parts: the MOSFETs that do the switching (plus the gate driver that drives them), the microcontroller running the firmware, and passives and PCB. Some Taiwanese vendors already sell ESCs as "non-PRC supply chain" products, but the claims should be read one at a time.

Sunrise Taiwan's ZST-ESC65A-4in1-S2 page says it is designed, manufactured and sealed entirely in Taiwan, passives included; runs AM32; is rated 65 A continuous per channel and 80 A peak for 10 seconds; covers 3S to 8S; supports PWM, DShot300 and DShot600; and the company calls it NDAA compliant ([Sunrise Taiwan](https://www.sunrisetaiwan.com.tw/zst-esc65a-4in1-s2-designed-manufactured-sealed-entirely-in-taiwan)). Taiphoon's Morakot 4-in-1 ESC page says the company states compliance with FY2020 NDAA Section 848, FY2023 NDAA Section 817 and the FY2024 NDAA / American Security Drone Act, and that procurement and country-of-origin information for all components is available under NDA ([Taiphoon](https://taiphoon.com.tw/morakot-4in1-esc)).

Both are the vendors' own statements, and neither of those two pages says who makes the MOSFETs. So my judgment is: if your project needs a trusted supply chain, you want more than the phrase "NDAA compliant"; you want the part number and origin for the MOSFET, gate driver and microcontroller in writing. This section only covers what to ask; it doesn't endorse either company.

---

## 8. 選協定與驗收的檢查清單｜Checklist for Protocol and Bring-Up

- **先確認電調支援哪些協定，再選。** 不支援就會得到不可預測的結果。
- **多旋翼先用 DShot600；大機長線用 DShot150。** 用雙向 DShot 的話偏好 DShot300 或 DShot600。
- **查飛控的計時器分組。** 同一組輸出要同一種協定。
- **換協定後重新確認輸出範圍，必要時重量推力曲線。**
- **試新命令組之前拆槳。**
- **要可信任供應鏈，就拿 MOSFET、閘極驅動器、微控制器的型號和原產地。**

- **Confirm which protocols the ESC supports before choosing.** An unsupported one gives unpredictable results.
- **Start multirotors on DShot600; use DShot150 for large aircraft with long leads.** For bidirectional DShot, DShot300 or DShot600 is preferred.
- **Check the autopilot's timer groups.** Outputs in one group must share a protocol.
- **After changing protocol, recheck the output range and remeasure the thrust curve if needed.**
- **Remove the props before trying a new command set.**
- **For a trusted supply chain, get part numbers and origins for the MOSFET, gate driver and microcontroller.**

---

## 工程師重點｜Engineer's Takeaways

1. **電調是六顆 MOSFET 加一個微控制器：靠反電動勢過零換相，死區和導通電阻是它的兩個代價。**
   **An ESC is six MOSFETs and a microcontroller: it commutates on back-EMF zero crossings, and dead time and on-resistance are its two costs.**
2. **DShot 是固定 16 位元的數位框架：11 位元油門（2000 級）加 CRC，不用校正。** 類比 PWM 的脈衝寬度靠電調自己的時鐘量，需要校正。
   **DShot is a fixed 16-bit digital frame: 11 bits of throttle (2000 steps) plus CRC, and it needs no calibration.** Analog PWM pulse width is measured with the ESC's own clock and needs calibration.
3. **選速度看機型和線長，不是越快越好。** 要可信任供應鏈，就要零件級的型號和原產地。
   **Pick the speed by airframe and lead length, not just the fastest.** For a trusted supply chain, ask for part-level numbers and origins.

---

## 下週預告｜Next Week

下一篇我想接著談電調調校：換相的提前角，和怎麼用馬達轉速去濾掉振動。這篇的六步換相和 DShot 遙測，是那些設定的基礎。｜Next I want to cover ESC tuning: the commutation advance angle, and using motor rpm to filter out vibration. The six-step commutation and DShot telemetry here are the groundwork for those settings.

---

## 本週無人機大新聞｜This Week's Big Drone News

### 1. 海軍 359.7 億元「遠鴞專案」首次開標流標｜Taiwan Navy's NT$35.97B VTOL Drone Tender Fails First Bid

預算 359 億 7,257 萬 4,000 元的海軍「遠鴞專案」商購 280 架智慧垂直起降型無人機案，由 12/18 延至 12/23 開標，僅與 Shield AI 合作的漢翔航空到場，未達 3 家廠商而流標；海軍將在一週內公告第二次開標（[蕃新聞](https://n.yam.com/Article/20261224412986)）。全案須符合非紅供應鏈與美國 Blue UAS 規範，並搭載 SAR、ISAR 與 MMTI 酬載，限縮了參標機型。

我的判斷是，流標反映的是 Blue UAS 加艦載雷達的門檻很窄；第二次開標會看出國內還有沒有第二組達標團隊。

Taiwan's Navy tender under the "Yuanxiao Project" (NT$35.97B for 280 smart VTOL drones) moved from Dec 18 to Dec 23 and failed to open after only AIDC—partnered with Shield AI—attended, short of the three-bidder minimum; a re-tender notice is due within a week ([Yam News](https://n.yam.com/Article/20261224412986)). Non-PRC rules, US Blue UAS status, and SAR/ISAR/MMTI radar payloads narrowed eligible platforms.

In my judgment, the failed opening reflects how tightly Blue UAS plus maritime radar narrow the field; the re-tender will test whether a second qualifying team exists.

### 2. 經濟部提 5 年逾 440 億元計畫；迅杰 ESC 模組本月送美驗證｜Taiwan Plans NT$44B Over 5 Years; ENE Sends ESC to US Customer

經濟部長龔明鑫 12/25 在首屆總統盃無人機競賽決賽表示，未來 5 年將編列逾 440 億元並結合公部門採購約 5 萬架無人機，另投入逾 100 億元研發與建置 20 餘處場域；他引述數據稱 2025 年（民國 114 年）產值達 129.4 億元，整機出口由 2024 年 1.4 億元增至 2025 年 29.5 億元，今年有望破百億元（[鉅亨網](https://news.cnyes.com/news/id/6705389)）。IC 設計廠迅杰 12/21 法說會則表示，與國內馬達廠合作開發的 ESC 模組本月已送交美國客戶驗證，第四季也簽下日本超輕量無人機委託開發合約，預估 2027 年無人機相關營收占比超過三分之一（[MoneyDJ](https://www.moneydj.com/kmdj/news/newsviewer.aspx?a=3292ae05-d75c-4f6a-a069-295fbcdaf8f7)）。

預算拉出內需，但外銷站不站得穩，關鍵仍在電調和馬達這類次系統能不能過美國客戶驗證。

At the Presidential Cup Drone Competition finals on Dec 25, Economy Minister Kung Ming-hsin outlined over NT$44B across five years, roughly 50,000 public-sector purchases, over NT$10B in R&D, and 20-plus test sites; he cited 2025 output of NT$12.94B and whole-drone exports rising from NT$140M in 2024 to NT$2.95B in 2025, with 2026 projected past NT$10B ([cnyes](https://news.cnyes.com/news/id/6705389)). On Dec 21, IC designer ENE Technology told investors an ESC module co-developed with a domestic motor maker went to a US customer for validation this month, alongside a Q4 Japanese ultralight-drone contract ([MoneyDJ](https://www.moneydj.com/kmdj/news/newsviewer.aspx?a=3292ae05-d75c-4f6a-a069-295fbcdaf8f7)).

Budgets create domestic volume, while export durability still depends on subsystems like ESCs and motors passing US customer validation.

### 3. 美第九巡迴法院將 DJI 強制令聲請排入 2027 年 2 月緊急審理｜Ninth Circuit Expedites DJI Mandamus Petition to Feb 2027

美國第九巡迴上訴法院 12/22 把 DJI 要求強制 FCC 作出裁定的聲請，排入 2027 年 2 月緊急案件日程，但未說明理由；隔天同一組三位法官讓 DJI 今年 2 月對 FCC 的訴訟繼續暫停但未駁回，待該聲請解決（[DroneXL](https://dronexl.co/2026/12/24/dji-ninth-circuit-stays-lawsuit-expedites-mandamus-february-2027/)）。兩項命令皆未判定 DJI 是否列入 FCC Covered List，對現有飛手暫無影響。

法律戰進度提前到明年第一季，但工程團隊在料表階段多半早已分線，不會等判決才動。

On Dec 22, the US Ninth Circuit placed DJI's mandamus petition—seeking to compel an FCC ruling—on its February 2027 emergency calendar without explanation; the next day the same panel kept DJI's February lawsuit against the FCC stayed rather than dismissed pending that petition ([DroneXL](https://dronexl.co/2026/12/24/dji-ninth-circuit-stays-lawsuit-expedites-mandamus-february-2027/)). Neither order rules on the FCC Covered List, leaving current operators unaffected for now.

The legal clock shifts into Q1 2027, though engineering teams have already split BOMs ahead of any court ruling.

### 4. 烏克蘭 Vampire K2 過關五角大廈 Gauntlet 2.5，赴密西根量產｜Ukraine's Vampire K2 Wins Pentagon Gauntlet 2.5

烏克蘭 SkyFall 與美國合作夥伴 KrateoSky 送測的 Vampire K2 可重複使用重型轟炸無人機，在密西根州 Camp Grayling 的五角大廈 Drone Dominance Gauntlet 2.5 評測中，成為 17 隊裡的 4 個優勝平台之一（[sUAS News](https://www.suasnews.com/2026/12/ukrainian-heavy-lifter-goes-stateside-vampire-k2-wins-pentagons-gauntlet-2-5-production-headed-to-michigan/)）。四家廠商共分約 3,200 萬美元初期訂單（最多 1,200 套系統與地面設備）；SkyFall 稱美規版重設內部零組件以符合 NDAA，由 KrateoSky 在密西根廠生產（公司說法）。

戰場驗證過的機體進美軍採購，一樣要先換成 NDAA 料件並落地美國產線——這跟第七節談的零件級查核是同一件事。

Ukraine's SkyFall and US partner KrateoSky placed among four winners out of 17 entrants at the Pentagon's Drone Dominance Gauntlet 2.5 trials at Camp Grayling, Michigan, with the reusable Vampire K2 heavy-lift drone ([sUAS News](https://www.suasnews.com/2026/12/ukrainian-heavy-lifter-goes-stateside-vampire-k2-wins-pentagons-gauntlet-2-5-production-headed-to-michigan/)). The four winners share about $32M in initial orders (up to 1,200 systems and ground gear); SkyFall states the US variant redesigned internal parts for NDAA compliance, with production planned in Michigan.

Even battle-proven airframes must swap internal parts to NDAA-compliant equivalents and localize assembly—the same part-level traceability covered in section 7.

### 5. 英國 SI 2026/1362 生效，新增 155 處國防場址禁飛區｜UK Adds 155 Defense No-Drone Zones Under SI 2026/1362

英國交通部 12/16 訂定的 SI 2026/1362 在 12/24 生效，未經許可在新增 155 處國防場址上空飛無人機即屬違法；加上今年 2 月已限制的 44 處，英國國防部稱總數近 200 處（[DroneXL](https://dronexl.co/2026/12/24/uk-no-drone-zones-155-bases-takedown-power/)）。高度上限為平均海平面起算 500 至 2,900 英尺，僅限無人機；《2026 年武裝部隊法》第 4 條處置權限 12/14 獲御准，但 legislation.gov.uk 仍列為尚未施行。

空域圍籬越畫越細，飛控與地面站的地理圍欄資料庫維護只會變成商用案的常態成本。

The UK's SI 2026/1362 took effect on Dec 24, banning unauthorized drone flights over 155 additional defense sites—nearly 200 total with 44 added in February ([DroneXL](https://dronexl.co/2026/12/24/uk-no-drone-zones-155-bases-takedown-power/)). Ceilings span 500–2,900 feet AMSL for drones only; Armed Forces Act 2026 Section 4 counter-drone powers received Royal Assent on Dec 14 but remain not yet in force on legislation.gov.uk.

As restricted zones multiply, maintaining geofence databases on flight controllers and ground stations becomes a recurring operating cost.

### 本週短訊｜Briefs

- **Amazon Prime Air 啟動堪薩斯州 Leawood 配送：** 12/24 起從密蘇里州 Raymore 附近物流中心起飛，包裹上限 5 磅（2.3 公斤）（[DroneXL](https://dronexl.co/2026/12/25/amazon-drones-leawood-kansas-missouri-hub/)）。｜**Amazon Prime Air:** launched Leawood, Kansas deliveries on Dec 24 from its Raymore, Missouri hub (5 lb / 2.3 kg limit).
- **烏克蘭攔截無人機簽約量增 5 倍：** 國防部 12/22 公布，採購局 DOT 2026 年攔截機簽約量為 2025 年 5 倍，未公開數量與金額（[DroneXL](https://dronexl.co/2026/12/23/ukraine-interceptor-drone-contracts-fivefold-2026/)）。｜**Ukraine DOT:** contracted 5x as many interceptor drones in 2026 as in 2025, without disclosing counts or spend.
- **美國空軍成立自主作戰整合小組 AWIC：** 12 月初成立、12/23 獲證實，由 Alan Matney 少將領導，統整無人機與機器人預算（[DroneXL](https://dronexl.co/2026/12/24/air-force-autonomous-warfare-integration-cell-awic-drone-robotics/)）。｜**USAF AWIC:** stood up in early December under Maj. Gen. Alan Matney to coordinate drone and robotics budgets.

---

## 下週可能發展｜What to Watch Next Week

- **海軍「遠鴞專案」第二次開標公告。** 12/23 流標後一週內公告，看是否有第二家達標團隊進場（[蕃新聞](https://n.yam.com/Article/20261224412986)）。｜**Taiwan Navy re-tender:** second notice due within a week of Dec 23's single-bidder opening.
- **1 月上旬三項美中法規時間點。** 賓州環保局 Prime Air 意見收件 1/4 截止（[Pennsylvania Bulletin](https://www.pacodeandbulletin.gov/Display/pabull?file=/secure/pabulletin/data/vol56/56-51/1864.html)）；美 ASDA 相關元件規則 1/7 生效（[Federal Register](https://www.federalregister.gov/documents/2026/12/08/2026-24845/american-security-drone-act-of-2023-unmanned-aircraft-system-uas-list-of-associated-elements)）；中國稀土出口管制暫停至 1/10（[商務部](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)）。｜**Early Jan:** PA DEP Prime Air comments close Jan 4; US ASDA rule takes effect Jan 7; China's rare-earth pause runs to Jan 10.
- **1/15 國防部 321.9 億元 5 型無人機開標。** 12/23 說明會確認每組押標金 5,000 萬元、簽約後 150 天交貨（[壹蘋新聞網](https://news.nextapple.com/finance/20261223/2FCFBB0CBF190E57A2BB7FB9A463C39E)）。｜**Jan 15 MND bid opening:** NT$50M bond per lot and 150-day delivery confirmed on Dec 23.
- **2027 年 1 月瑞典哥德堡 4G BVLOS 試營運。** Remote Aero 稱獲瑞典交通局核准以 250 克以下固定翼經 4G 飛 BVLOS（公司說法，尚未見主管機關公告，[DroneXL](https://dronexl.co/2026/12/24/remote-aero-sweden-bvlos-approval-sub-250g-4g-gothenburg/)）。｜**Jan 2027 Sweden 4G BVLOS:** Remote Aero claims sub-250g 4G BVLOS approval starting Jan (vendor claim; no public agency notice yet).

---

**ChaoWei｜無人機工程師｜Drone Engineer**

履歷｜Resume：[cwliao.com](https://cwliao.com)

連載頁｜Series：[無人機開發 52 週｜Drone Dev in 52 Weeks](__BASE__series/drone/index.html)
