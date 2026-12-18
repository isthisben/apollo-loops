# What was already in public

[Listening edition](../index.html) · [Full findings](../FINDINGS.md) · [Source method](METHODS.md)

These are rediscoverable recordings. A compelling line on a little-used channel might already be searchable, remembered by a controller, or discussed by a listener. The strongest evidence is what the tape adds beside the public record. No entry claims a first hearing or a first publication.

## How to read these checks

- The [index inventory](transcript-index.csv) lists two edited mission timelines (31,858 rows) and 96 automatic channel indexes (8,668,656 rows) from Apollo in Real Time, with source URLs and file hashes. That is text coverage. The audio screen was limited to the windows in [the methods](METHODS.md).
- [Every selected cue](transcript.csv) was compared with the edited timeline for its mission. Count timestamps sharing at least one normalized five-word string. The test ignores case, apostrophes, punctuation, formatting and unintelligible markers. 918 cues had five or more words. The remaining 617 are marked `short`. Numbers written differently, omissions and five-word strings broken across rows can escape the test. Ordinary phrases cause incidental hits.
- The automatic-index score compares up to four adjacent rows starting within 14 seconds of a cue, using character-level partial similarity with a penalty for short matches. It is a search aid. A high score is not a measure of truth or public familiarity. The returned time is the first indexed row in the span. Slot 10 has no corresponding player index. Slot 18 is the duplicate-index fallback where the accident reel’s 17 has no local rows.
- The [search ledger](searches.csv) records 283 query entries across 101 search groups used for these stories. The [forum inventory](forum-index.csv) lists 375 public thread titles. 56 thread bodies were cached for closer review. Searches covered mission journals, engineering and accident reports, oral histories, broadcast material and listener discussions. Web coverage changes. Search misses cannot establish novelty.
- [Link checks](link-checks.csv) record 137 cited references, including repeated uses of the same document. For web pages the tests look for the linked anchor when specified. For PDFs the automated test checks the file header. Page references were selected from the documents separately. A working link by itself cannot validate a statement.

## Where the public transcript repeats a phrase

After setting aside comparison feeds 06, 14 and 50, three selected lines share a five-word string with the public timeline within two minutes. Two concern the antenna and computer restart. The third is public commentary carried on a technical feed. They are retained as context, with no claim that the words are private.

| Recorded GET | Position | Selected words | Nearby timeline GET |
|:---|:---|:---|:---|
| [055:55:13.01](../index.html#restart/53/0.61) | 53 | We went to wide beam width. | 055:56:42 |
| [055:55:15.55](../index.html#restart/22/3.15) | 22 | [unintelligible] We’ve had a hardware restart. | 055:55:29 |
| [142:43:19.21](../index.html#thanks/43/4.81) | 43 | Ship Iwo Jima has been flashed up on one of our large screens, uh, for all the flight controllers to watch. | 142:42:58 |

## Listening tests by finding


<a id="papers"></a>
### 01 / Two jobs on paper

[Who has the lifeboat procedures?](../FINDINGS.md#papers) · [Listen from 0:42](../index.html#order-log/mix-51-57/42) · [MP3](../clips/order-log/order-log-L51-R57.mp3)

Keep the requests for data and procedures separate. Listen for two copies on the left and a question about the lifeboat cases on the right.

Controller Robert Heselmeyer told NASA he remembered lifeboat procedures but could not find them. A listener previously marked the early lifeboat question. The operations report places consideration of the LM as a lifeboat as early as 056:14. What the recordings add is the trail of individual requests, handoffs and a second job running alongside. The telemetry printout, the power-switching instructions and the lifeboat cases are distinct. There is no evidence that one missing document held up the rescue.

230 selected cues across 15 excerpts. Search groups in [the ledger](searches.csv) include `lifeboat-cases`, `lifeboat-print`, `copies-extra`, `ground-copy`, `earlier-life`, `dlog`, `print-job`, `print-check`, `ptube`, `tubes-names`, `telmu-name`.

- [NASA · Heselmeyer recalls the search, pp. 35–36](https://www.nasa.gov/wp-content/uploads/2025/08/heselmeyerrh-11-12-04.pdf#page=35)
- [NASA · Apollo 13 console roster, shifts 3 and 4](https://klabs.org/history/history_docs/jsc_t/flight_controllers.pdf#page=166)
- [Mission Operations Report · early consideration, III-11](https://ntrs.nasa.gov/api/citations/19710010485/downloads/19710010485.pdf#page=20)
- [Earlier listener · the first question](https://forum.apolloinrealtime.org/index.php?topic=117.0)
- [Flight Journal · Haise discusses the LM](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0562848)
- [Flight Journal · tank 1 heater](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564000)
- [Flight Journal · fans](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564152)
- [Flight Journal · the D-log](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564431)
- [Flight Journal · minimum power](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564453)
- [Flight Journal · BMAG 1](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564643)
- [Flight Journal · tape recorder](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0565959)
- [Flight Journal · fuel cell 3](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0570048)
- [Flight Journal · the accidental broadcast](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0570612)
- [Flight Journal · the case for isolation](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0571223)
- [Flight Journal · computer memory](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0572154)
- [Flight Journal · the papers on the ground](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0572312)
- [Flight Journal · platform alignment](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0572713)
- [Flight Journal · activating LM power](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0573641)
- [NASA · Schiesser on hard copies in the P-tube, p. 28](https://www.nasa.gov/wp-content/uploads/2025/08/schiesserer-11-2-06.pdf#page=28)

<a id="switchboard"></a>
### 02 / A documented call with a second conversation

[“Who’s calling for him?”](../FINDINGS.md#switchboard) · [Listen from 0:04](../index.html#briefing/mix-52-16/4) · [MP3](../clips/briefing/briefing-L52-R16.mp3)

Stay past Stafford’s first answer. The question on the engineering circuit is which readings the team could stand to lose.

Two moments were already flagged in 2020, the call and the check of Lovell’s arithmetic. The first post describes Stafford placing the call. Comm Control records it coming in. The playback connection was already under review before the White House rang. The last four excerpts follow a later, data-only request. No evidence here of anyone erasing a recording, delaying the rescue or giving up on hearing the voice permanently.

306 selected cues across 20 excerpts. Search groups in [the ledger](searches.csv) include `white-patch`, `playback-scope`, `whitehand`, `playback-retold`, `conditions`, `whiteidentifier`, `reed-white`, `stafford-two`, `apology`, `quarter-inch`, `playback`.

- [Previous listener · Stafford and the vice president](https://forum.apolloinrealtime.org/index.php?topic=49.0)
- [Another White House inquiry, 058:18](https://forum.apolloinrealtime.org/index.php?topic=116.0)
- [Flight Journal · radio check](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0580028)
- [Flight Journal · battery A](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0580353)
- [Flight Journal · alignment](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0580622)
- [Flight Journal · attitude display](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0581841)
- [NASA · Vice President Spiro Agnew at launch](https://www.nasa.gov/history/50-years-ago-apollo-13-off-to-the-moon/)
- [Earlier listener · Lovell’s arithmetic](https://forum.apolloinrealtime.org/index.php?topic=218.0)
- [Flight Journal · Lovell requests the check](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0580403)
- [Flight Journal · power down](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0563337)
- [Flight Journal · panel survey](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564806)
- [Flight Journal · battery charge](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0572640)
- [Flight Journal · return time](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0591836)
- [Flight Journal · first call after the replay](https://apollojournals.org/afj/ap13fj/10day3-free-return.html#0594112)

<a id="seven-amps"></a>
### 03 / A broadcast question and two estimates

[The price of keeping the air breathable](../FINDINGS.md#seven-amps) · [Listen from 0:08](../index.html#seven/mix-57-50/8) · [MP3](../clips/seven/seven-L57-R50.mp3)

Listen for the conditional estimate on the left. The seven-amp reaction on the right is quieter than the main circuit.

The press exchange was broadcast. The public Flight transcript flags the stray conversation at 059:39:49 and tentatively suggests life support. The automatic index of 57 includes the compressor plan. The comparison puts all three together. These are related proposals, with no evidence of a single conversation or a decision just then. The crew ultimately used command module cartridges, bags and lunar module hoses. Listen for the repeated voices on 57. This is a damaged blend of two feeds.

114 selected cues across 6 excerpts. Search groups in [the ledger](searches.csv) include `suitfan1`, `suitfan2`, `suitfan3`, `crosstalk13`, `lithpress`, `pandemonium`, `waterbudget`, `presser-video`, `presser-words`, `span-puddy`.

- [Flight · note at 059:39:49](https://apolloinrealtime.org/13/?t=059:39:49&ch=50)
- [LM track · the other proposal](https://apolloinrealtime.org/13/?t=059:40:24&ch=57)
- [Flight Journal · press attendees](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0585002)
- [CBS coverage · 51:11 in the broadcast](https://tv.normanmailer.us/programs/3-cbs-news-live-coverage-of-apollo-13-cm-explosion-4-14-1970-1.01-a.-m-5.31-a.-m/3-cbs-news-live-coverage-of-apollo-13-cm-explosion-4-14-1970-1-01-a-m-5-31-a-m/#t-3071)
- [Flight Journal · computer handover](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0592803)
- [Flight Journal · radio gap](https://apollojournals.org/afj/ap13fj/10day3-free-return.html#0593650)
- [Flight Journal · call from Aquarius](https://apollojournals.org/afj/ap13fj/10day3-free-return.html#0594119)
- [Flight Journal · looking for stars](https://apollojournals.org/afj/ap13fj/10day3-free-return.html#0594340)
- [Mission report · what they used, 6-10](https://ntrs.nasa.gov/api/citations/19710003598/downloads/19710003598.pdf#page=44)
- [NASA drawing · suit fans and hoses](https://ntrs.nasa.gov/api/citations/19710003598/downloads/19710003598.pdf#page=45)
- [Earlier listeners · two feeds on 57](https://forum.apolloinrealtime.org/index.php?topic=389.0)
- [Later cartridge conference · 077:27:44](https://forum.apolloinrealtime.org/index.php?topic=91.0)
- [Later work on the adapter · 081:28:50](https://forum.apolloinrealtime.org/index.php?topic=102.0)

<a id="argument"></a>
### 04 / A disagreement during crew rest

[The argument over a minus sign](../FINDINGS.md#argument) · [Listen from 0:33](../index.html#asc-support/20/33) · [MP3](../clips/asc-support/asc-support-s20-clean.mp3)

Hear the repeated challenge about the simulations before comparing the two later instructions about the sign.

The launch-targeting memo lists powered flight arc in degrees as a ground calculation input. Neither the memo nor the mission report narrates this dispute. The public timeline is nearly empty here during the crew rest period. The last clip is an instruction to run a launch-window calculation. It does not show what was finally loaded aboard Eagle, or prove that a wrong value ever endangered the crew. NASA reports normal insertion and rendezvous after liftoff at 124:22:00.8.

131 selected cues across 9 excerpts. Search groups in [the ledger](searches.csv) include `sims`, `bias`, `lunar-ascent`, `arc-number`, `arc-fido`, `arc-plan`, `arc-verify`, `arc-bostick`, `double-talk`.

- [Launch targeting · inputs, printed p. 2](https://www.ibiblio.org/apollo/Documents/68-FM-67.pdf#page=7)
- [Mission G · Moon-centered coordinates, p. 4.1-53](https://www.ibiblio.org/apollo/Documents/RTCC%20Operations%20Support%20Plan%20for%20Mission%20G.pdf#page=441)
- [Mission report · ascent, printed p. 73](https://ntrs.nasa.gov/api/citations/19710015566/downloads/19710015566.pdf#page=85)
- [Public timeline · crew rest](https://apolloinrealtime.org/11/?t=119:51:04)
- [Public timeline · wake-up configuration](https://apolloinrealtime.org/11/?t=120:58:42)

<a id="gone"></a>
### 05 / Two different deadlines

[“Tell me when I’m gonna lose it.”](../FINDINGS.md#gone) · [Listen from 0:42](../index.html#gone/mix-16-19/42) · [MP3](../clips/gone/gone-L16-R19.mp3)

Keep the time at 0:42. Switch the right ear to Recovery, then compare the tape request with the pressure call.

The Flight Journal records the oxygen-fan command. Listeners have previously flagged RETRO’s earlier direct-abort discussion and the later call to consider the lunar module. This comparison adds the weather inquiry, the phone call, the rewind point and the demand for a pressure trend. “Gone” is a working assessment. Tank 1 still had pressure. No one on the call knows how long it will last.

85 selected cues across 2 excerpts. Search groups in [the ledger](searches.csv) include `gone`, `pressure`, `twenty-four`, `playback`.

- [Flight Journal · tank 1 fans](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564152)
- [Flight Journal · later isolation order](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0565707)
- [NASA · failure sequence](https://www.nasa.gov/history/detailed-chronology-of-events-surrounding-the-apollo-13-accident/)
- [Direct return estimates · Table 2, p. 12](https://ntrs.nasa.gov/api/citations/20090026451/downloads/20090026451.pdf#page=12)
- [Earlier listener · RETRO at 056:40](https://forum.apolloinrealtime.org/index.php?topic=457.0)
- [Earlier listener · EECOM at 056:42:58](https://forum.apolloinrealtime.org/index.php?topic=92.0)

<a id="quantity"></a>
### 06 / An earlier conversation about a known fault

[“Maybe it’ll help.”](../FINDINGS.md#quantity) · [Listen from 0:21](../index.html#stir-talk/17/21) · [MP3](../clips/stir-talk/stir-talk-s17-clean.mp3)

The time is 047 hours, well before the final stir. Listen for the change from the capacitance explanation to the exchange as the call ends.

Listeners have already linked the gauge failure and the follow-up call. The Review Board allowed several electrical explanations and found no evidence directly linking this failure to the accident’s initiation. Its timeline and the mission report differ by a few seconds near 046:40. Both put the failure more than three minutes before the first exchange here. Two more stirs intervened before the one just ahead of the accident.

81 selected cues across 7 excerpts. Search groups in [the ledger](searches.csv) include `noise`, `short`, `gauge2`, `stir13`, `probe13`.

- [Flight Journal · wake-up](https://apollojournals.org/afj/ap13fj/07day3-before-the-storm.html#0464338)
- [Flight Journal · breakfast and radio break](https://apollojournals.org/afj/ap13fj/07day3-before-the-storm.html#0464724)
- [Flight Journal · Houston tells the crew](https://apollojournals.org/afj/ap13fj/07day3-before-the-storm.html#0473943)
- [Mission report · printed p. 5-3](https://ntrs.nasa.gov/api/citations/19710003598/downloads/19710003598.pdf#page=24)
- [Review Board · prelaunch test, p. 4-22](https://ntrs.nasa.gov/api/citations/19700076776/downloads/19700076776.pdf#page=131)
- [Review Board · possible failures, p. 4-27](https://ntrs.nasa.gov/api/citations/19700076776/downloads/19700076776.pdf#page=136)
- [Review Board · accident initiation, p. 4-37](https://ntrs.nasa.gov/api/citations/19700076776/downloads/19700076776.pdf#page=146)
- [Earlier listener · quantity gauge](https://forum.apolloinrealtime.org/index.php?topic=69.0)
- [Earlier listener · troubleshooting](https://forum.apolloinrealtime.org/index.php?topic=70.0)
- [Earlier listener · later stir at 051 hours](https://forum.apolloinrealtime.org/index.php?topic=178.0)

<a id="site-tapes"></a>
### 07 / A recorder channel outside the player menu

[Keep everything](../FINDINGS.md#site-tapes) · [Listen from 0:18](../index.html#retain/mix-10-16/18) · [MP3](../clips/retain/retain-L10-R16.mp3)

The left side starts talking about keeping data before the right side asks about the stir. The order cannot be a reaction to the later failure.

The Flight Control Division’s April 28 report records a change in the site data-tape rule, from 24 to 72 hours before shipment to Goddard. The first discussion starts before the accident. Nothing here says the accident caused the change. The later retention order has a different scope and starting time. EECOM’s question has circulated in a documentary. The parallel conversations and the objections to keeping the recordings are the point here. The beam call was already known. The hard-copy time differs from the later Review Board chronology.

116 selected cues across 8 excerpts. Search groups in [the ledger](searches.csv) include `tapes13`, `tapes13b`, `home`, `stir`, `pressure`, `preserve`, `playback`, `threshold-case`, `hardcopy`, `antenna-wide`, `beam-record`.

- [Mission Operations Report · Site Data Tapes, printed E-14](https://ntrs.nasa.gov/api/citations/19710010485/downloads/19710010485.pdf#page=126)
- [NASA · measured acceleration](https://www.nasa.gov/history/detailed-chronology-of-events-surrounding-the-apollo-13-accident/)
- [Flight Journal · first spacecraft report](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0555519)
- [Flight Journal · reconnect attempts](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0555845)
- [2017 Mission Control · caption index](https://www.subtitlecat.com/subs/109/Mission%20Control%20The%20Unsung%20Heroes%20Of%20Apollo%20-%202017.html)
- [Flight Journal · gyro readback](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0584448)
- [Flight Journal · alignment](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0584519)
- [Flight Journal · Haise on the quantity gauge](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0555704)
- [Flight Journal · the number reaches Flight](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0560045)
- [Mission Operations Report · early suspicion, III-9](https://ntrs.nasa.gov/api/citations/19710010485/downloads/19710010485.pdf#page=18)
- [Review Board · the antenna, 4-44](https://ntrs.nasa.gov/api/citations/19700076776/downloads/19700076776.pdf#page=153)
- [Review Board · finding 31, 5-24](https://ntrs.nasa.gov/api/citations/19700076776/downloads/19700076776.pdf#page=197)
- [Earlier listener · restart](https://forum.apolloinrealtime.org/index.php?topic=87.0)
- [Earlier listener · the beam change](https://forum.apolloinrealtime.org/index.php?topic=96.0)
- [Flight Journal · restart report](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0555528)

<a id="touchdown"></a>
### 08 / A familiar landing on different feeds

[Thirteen feet. Eight feet. Thirteen feet.](../FINDINGS.md#touchdown) · [Listen from 0:46](../index.html#longlanding/mix-34-22/46) · [MP3](../clips/longlanding/longlanding-L34-R22.mp3)

Keep listening after engine stop. The readouts and the exchange on Guidance are on different feeds.

The landing and the radio calls are familiar. The comparison is between positions, including a running commentary absent from the crew transcript. The numbers are what a voice reads aloud. They do not establish Eagle’s actual height after contact. The 60 and 30 calls were operational margins, not a literal countdown to dry tanks.

33 selected cues across 1 excerpt. Search groups in [the ledger](searches.csv) include `everyday`, `relax`, `recovery`, `rcs`.

- [Lunar Surface Journal · final approach](https://apollojournals.org/alsj/a11/a11.landing.html#1024502)
- [Lunar Surface Journal · contact probe](https://apollojournals.org/alsj/a11/a11.landing.html#1024540)
- [NASA · Apollo 11 mission summary](https://www.nasa.gov/wp-content/uploads/static/history/SP-4029/Apollo_11a_Summary.htm)

<a id="christmas"></a>
### 09 / The cause of an unwanted push

[What would a day cost?](../FINDINGS.md#christmas) · [Listen from 0:03](../index.html#backtrack/mix-46-50/3) · [MP3](../clips/backtrack/backtrack-L46-R50.mp3)

Compare the source proposed on SPAN with the calculation requested on Flight. The references to an earlier landing involve a separate use of velocity change.

Delta-v is change in velocity. Flight wants to infer the source of a push. The planner is estimating the push needed to return. The crew had reported venting and EECOM had already mentioned cryogenics to Flight at 056:23:22. The figures here are rough. The published options for a burn at 60 hours give 6,079 and 10,395 feet per second for splashdowns at 118:12 and 094:15. Neither burn took place.

116 selected cues across 4 excerpts. Search groups in [the ledger](searches.csv) include `xmas`, `abort13`, `vent13-three`, `vent13-four`, `midpacific`, `sphere-start`.

- [Flight · EECOM raises cryogenics](https://apolloinrealtime.org/13/?t=056:23:22&ch=50)
- [Flight · work backwards from the push](https://apolloinrealtime.org/13/?t=056:27:11&ch=50)
- [Flight Journal · change of antenna](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0562748)
- [Guidance, Navigation, and Control Challenges · Table 2, p. 12](https://ntrs.nasa.gov/api/citations/20090026451/downloads/20090026451.pdf#page=12)
- [Flight Control Division · abort options, printed B-5](https://ntrs.nasa.gov/api/citations/19710010485/downloads/19710010485.pdf#page=79)
- [Flight Journal · abort data given to the crew](https://apollojournals.org/afj/ap13fj/07day3-before-the-storm.html#0473832)
- [Flight Journal · Omni Charlie](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0560409)
- [Flight Journal · fuel cell readings](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0560532)
- [NASA · main bus B warning](https://www.nasa.gov/history/detailed-chronology-of-events-surrounding-the-apollo-13-accident/)

<a id="keyboard"></a>
### 10 / Comparing ground computers

[Two computers, two answers](../FINDINGS.md#keyboard) · [Listen from 0:12](../index.html#numbers-first/mix-53-45/12) · [MP3](../clips/numbers-first/numbers-first-L53-R45.mp3)

Keep the direction of the comparison clear. A difference between ground readouts cannot be used as Eagle’s altitude error.

A 2016 discussion already quotes the P64 warning. The ground computer plan identifies MOC as the Mission Operational Computer and DSC as its dynamic standby. The differences here are arithmetic on the spoken figures. Neither pair establishes an error in Eagle’s actual height, a failed computer, an out-of-tolerance condition or the cause of an alarm. The tapes do not specify how the last number was chosen.

65 selected cues across 4 excerpts. Search groups in [the ledger](searches.csv) include `p64`, `numbers`, `numbers3`, `numbers4`, `numbers5`, `radar11`, `tolerance`.

- [Mission G · Dynamics and the two computer operators](https://www.ibiblio.org/apollo/Documents/RTCC%20Operations%20Support%20Plan%20for%20Mission%20G.pdf#page=22)
- [Mission G · keeping DSC in step](https://www.ibiblio.org/apollo/Documents/RTCC%20Operations%20Support%20Plan%20for%20Mission%20G.pdf#page=25)
- [Mission G · computer names](https://www.ibiblio.org/apollo/Documents/RTCC%20Operations%20Support%20Plan%20for%20Mission%20G.pdf#page=242)
- [Surface Journal · radar positions](https://apollojournals.org/alsj/a11/a11.landing.html#1022714)
- [Surface Journal · 1201](https://apollojournals.org/alsj/a11/a11.landing.html#1024219)
- [Surface Journal · display and delta H](https://apollojournals.org/alsj/a11/a11.landing.html#1023914)
- [Surface Journal · seven minutes into descent](https://apollojournals.org/alsj/a11/a11.landing.html#1024008)
- [Surface Journal · program change](https://apollojournals.org/alsj/a11/a11.landing.html#1024112)
- [Prior quotation · 2016 discussion](https://boards.straightdope.com/t/modern-cell-phone-vs-lunar-lander-computer/760772)

<a id="pressure"></a>
### 11 / A change in how a reading is treated

[Fourteen minutes to believe a gauge](../FINDINGS.md#pressure) · [Listen from 0:03](../index.html#fear/16/3) · [MP3](../clips/fear/fear-s16-clean.mp3)

Compare the earlier question to Larry, then this second call. The speaker still considers more than one explanation.

The Flight circuit and the crew radio document the power-down and the decision to close the reactant valves. Closing them would isolate a fuel cell for the rest of the flight. The last clip catches the objection over seven minutes before the first order to close the valves on cell 3. Flight already knew there was oxygen trouble.

26 selected cues across 3 excerpts. Search groups in [the ledger](searches.csv) include `fear`, `pressure`, `throat`, `valve`.

- [Flight Journal · helium valve](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0560002)
- [Flight Journal · radio before the exchange](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0561352)
- [Flight Journal · power-down passed to the crew](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0561608)
- [Flight Journal · panel readings](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0564908)
- [Flight Journal · cell 3](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0565707)
- [Flight Journal · cell 1](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0571504)

<a id="breaker"></a>
### 12 / An unused contingency

[What if the checklist stops the engine early?](../FINDINGS.md#breaker) · [Listen from 0:07](../index.html#arm/56/7) · [MP3](../clips/arm/arm-s56-clean.mp3)

Listen for what would have to happen near the end of the burn. The first operational problem under discussion is starting it.

The broken pushbutton and Aldrin’s felt-tip pen are well known. These tapes document a specific fallback and its consequence. The contingency was never used. At 123:20:47 Houston told the crew the circuit looked good. Nothing here establishes that a pen was the only way off the Moon. A listener previously linked Flight’s later briefing. The earlier GOSS 4 reasoning can be heard during an unrelated countdown on Flight Dynamics. There is a crude remark about a woman in the preceding exchange. The recordings establish what was said. They cannot establish who she was, whether anyone went anywhere, or whether the countdown referred to her. The two episodes are presented in time order. No one is identified by inference.

66 selected cues across 6 excerpts. Search groups in [the ledger](searches.csv) include `arm`, `snap`, `control11`, `retro`, `retro2`, `prelude`, `arm`.

- [Surface Journal · crew report and debrief](https://apollojournals.org/alsj/a11/a11.posteva.html)
- [Mission report · broken knob, p. 196](https://ntrs.nasa.gov/api/citations/19710015566/downloads/19710015566.pdf#page=208)
- [Crew circuit check · 123:20:47](https://apolloinrealtime.org/11/?t=123:20:47)
- [Earlier listener · report and contingency](https://forum.apolloinrealtime.org/index.php?topic=491.0)
- [Apollo in Real Time · FIDO at 117:31:50](https://apolloinrealtime.org/11/?t=117:31:50&ch=20)
- [Flight Dynamics · the count](https://apolloinrealtime.org/11/?t=117:32:36&ch=20)
- [Mission report · broken breaker, printed p. 196](https://ntrs.nasa.gov/api/citations/19710015566/downloads/19710015566.pdf#page=208)

<a id="softball"></a>
### 13 / A phone search that listeners had already traced

[The calls out of Houston](../FINDINGS.md#softball) · [Listen from 0:05](../index.html#softball/mix-5-16/5) · [MP3](../clips/softball/softball-L05-R16.mp3)

The name is spelled on the call to Security. The voice at home answers to a first name. The simultaneous tank check is a separate conversation.

In 2021 a listener linked the ballpark calls and the call home. Fendell himself told NASA about the game in 2000. Both calls to the park name him. The man at home answers to Ed. The wording in the oral history differs. Here the original calls are paired with the simultaneous vent report, tank discussion, fuel cell instructions and the earlier search for a phone number. NASA’s preflight staffing sheet lists James R. Fucci on Procedures, shift 3. Listeners have already identified the Mitchell call. Louise, Al, “boss” and the Apollo 14 crew record point to Alan Shepard’s household. No surname is spoken for Al. The recorder label BOOSTER does not establish a job. The television report and the other callers’ locations are unconfirmed.

137 selected cues across 10 excerpts. Search groups in [the ledger](searches.csv) include `softball`, `justhome`, `phone-web`, `edrelative`, `phonebook13`, `fendell-earlier`, `tv`, `wife`, `lifeboat`, `pinsetter`, `bowler`, `boss`, `mitchell2`, `shepard-web`, `role`.

- [Fendell oral history, pp. 48–49](https://apollojournals.org/alsj/Fendell-OralHist.pdf#page=48)
- [Flight Journal · vent and fuel cell pumps](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0562519)
- [Flight Journal · radio gap](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0570201)
- [Earlier listener · three Fendell calls](https://forum.apolloinrealtime.org/index.php?topic=304.0)
- [Earlier listener · call in more people](https://forum.apolloinrealtime.org/index.php?topic=104.0)
- [Further discussion of the search](https://forum.apolloinrealtime.org/index.php?topic=391.0)
- [NASA · flight controller roster cover](https://klabs.org/history/history_docs/jsc_t/flight_controllers.pdf#page=165)
- [Procedures · James R. Fucci, shift 3](https://klabs.org/history/history_docs/jsc_t/flight_controllers.pdf#page=166)
- [Flight Journal · battery A](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0563555)
- [Flight Journal · surge tank](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0563615)
- [Flight Journal · getting control of Aquarius](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0582538)
- [Flight Journal · charge battery A](https://apollojournals.org/afj/ap13fj/09day3-lifeboat.html#0572640)
- [Apollo 14 press kit · Shepard and Louise](https://www.nasa.gov/wp-content/uploads/static/apollo50th/pdf/A14_PressKit.pdf#page=74)
- [Apollo 14 press kit · Mitchell](https://www.nasa.gov/wp-content/uploads/static/apollo50th/pdf/A14_PressKit.pdf#page=82)
- [Flight Journal · shift handover](https://apollojournals.org/afj/ap13fj/08day3-problem.html#0570612)
- [Earlier listener · Mitchell calls home](https://forum.apolloinrealtime.org/index.php?topic=74.0)
- [Further discussion of the call](https://forum.apolloinrealtime.org/index.php?topic=75.0)

<a id="ice"></a>
### 14 / A diagnosis while pressure is still rising

[“Whatever that means.”](../FINDINGS.md#ice) · [Listen from 0:02](../index.html#frozen/mix-56-50/2) · [MP3](../clips/frozen/frozen-L56-R50.mp3)

Compare the explanation on GOSS 4 with the exchange on Flight, then the later warning in the Surface Journal.

The frozen fuel is documented in the mission report. The Surface Journal prints the warning sent to the crew at 103:20:52, between the clips. The trapped fuel warmed, pressure rose and the blockage thawed. They were discussing possible outcomes. There was no explosion.

21 selected cues across 2 excerpts. Search groups in [the ledger](searches.csv) include `rupture`, `control11`.

- [Lunar Surface Journal · blockage, report and interviews](https://apollojournals.org/alsj/a11/a11iceclog.html)
- [Crew warning · 103:20:52](https://apolloinrealtime.org/11/?t=103:20:52&ch=14)

<a id="blackout"></a>
### 15 / Praise during a wait for word from the crew

[The thank-you comes before the answer](../FINDINGS.md#blackout) · [Listen from 0:04](../index.html#thanks/16/4) · [MP3](../clips/thanks/thanks-s16-clean.mp3)

The support list starts before radio contact resumes. The public-address commentary elsewhere in this excerpt also appears on the public timeline.

The public record tracks the wait for contact. The exchange on the engineering circuit is separate. This is praise before confirmation of the crew’s return. The nicknames below are transcribed by sound, with no attempt to infer surnames.

8 selected cues across 1 excerpt. Search groups in [the ledger](searches.csv) include `blackout`.

- [Flight Journal · blackout and Swigert’s reply](https://apollojournals.org/afj/ap13fj/29day6-returnhome.html#1424608)
- [Apollo in Real Time · public commentary](https://apolloinrealtime.org/13/?t=142:42:58)
