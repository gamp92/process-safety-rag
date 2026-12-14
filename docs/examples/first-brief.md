# Pre-HAZOP Incident Brief

**Unit or change:** Adding a bypass around the level control valve on a distillation column bottoms line

## Similar incidents

- **Tosco Avon Refinery naphtha fire (1999):** The closest match. Management did not run an MOC review for operating the naphtha stripper level control bypass partially open for a prolonged period[1], and the CSB found that this practice led to semisolid material building up in the control valve piping and drain lines, as well as erosion/corrosion of the valve seat and disc.[1] Post-incident testing showed the bypass leaked at a rate equal to a 1.5-inch hole when closed (FTI Anamet found the bypass valve eroded enough that, shut, it passed flow equal to a 1.5-inch-diameter hole.[2]). The corrosion was worsened by chlorides that reached the fractionator and naphtha draw piping when reflux carried excessive water.[2]

- **BP Husky Oregon chemical release and fire (2022):** The level-control bypass here was a field-only valve. The bypass around the control valve to Light Virgin Naphtha Storage could only be opened in the field, and the valve carried an "Open with Caution" sticker.[3] Investigators also found that no operating procedure referenced opening this bypass.[3] During a high-level event, operators improvised by sending liquid to a bypassed unit, and the closed ROEIV on the Absorber Stripper Tower bottoms made the overflow through the bypass line reach the Fuel Gas Mix Drum faster, leaving board operators less time to respond.[4]

- **BP Texas City refinery explosion (2005):** This is a high-level consequence case rather than a bypass case. The CSB found the raffinate splitter completely liquid-full (flooded), with a layer of sub-cooled liquid at the top and downstream equipment filled with nitrogen.[5]

- **BP Whiting refinery (2005):** This is a level-instrument failure case. A newly installed level transmitter failed, leading to overfilling the tower while the tower outlet valve was closed.[6] The overfill led to the filling of a flare knockout drum and liquid flow into the fuel gas system, causing flames to shoot out of two furnace fire boxes.[6] Other pressure indicators on the tower that could have provided additional information on the high level condition were not working.[6]

- **First Chemical Corp. (2002):** Partial match only. The excerpt covers a steam reboiler supply where the flow control valve has a bypass line around it containing a manual block valve.[7] The same excerpt notes that eight temperature indicators were positioned throughout the column, though they were not equipped with alarms.[7] The excerpt does not describe the incident outcome, so I cannot draw a causal lesson from it.

The passages do not cover a bottoms-line level bypass on a distillation column specifically. The Tosco and Husky Oregon cases are the closest analogs.

## Causes and failed safeguards

- **Missing management of change:** At Tosco, the bypass was run in a semi-open state for months without MOC review, though API 750 recommends conducting an MOC review for changes in technology that include bypass connections around equipment that is normally in service.[1]
- **Unprocedured, hard-to-reach bypass:** At Husky Oregon, the field-only bypass was not covered by procedure, and the CSB judged that there may have been insufficient time available to open the bypass[3] during the event.
- **Unclear operator instructions:** At Husky Oregon, the board operators did not have clear instructions about how to manage Crude 1 Overhead Accumulator Drum high level.[4]
- **Level instrumentation reliability:** At Whiting, a failed transmitter defeated the level control, and backup indication was also unavailable. The CSB cites Kister's view that facilities should "refrain from proceeding with a startup when a reliable level indication is absent"[6].
- **Redundant high-level detection:** Redundant level instrumentation extending above the range of the primary column level instruments is valuable for detecting excessive liquid levels[6], but only if it is maintained and correctly calibrated.

## Questions for the HAZOP team

1. **Tosco scenario:** Under what conditions can the new bypass be left partly open, and has an MOC been done for that operating mode? If it is ever left partly open, what erosion, corrosion, and solids-buildup checks apply to the bypass seat and drain piping?
2. **Tosco scenario:** What is the leak rate of the bypass when it is nominally closed, and does it match the design assumption for the bottoms line?
3. **Husky scenario:** Can the bypass be operated from the control room, or only in the field? If only in the field, how much time would operators have to reach it during a high-level event, and is there a written procedure for its use?
4. **Husky scenario:** If an outlet block valve on the column bottoms is closed while the bypass is open, where does the liquid go, and how quickly would downstream equipment be overwhelmed?
5. **Whiting scenario:** If the level transmitter fails low or high, does the bypass open or stay closed? What independent high-level indication and alarm would alert operators, and is it tested?
6. **Texas City scenario:** What is the high-high level alarm and trip setpoint relative to the column's overflow path to the overhead or downstream vapor systems, and is that path independent of the level control loop?
7. **General:** Who approves the bypass as a permanent or temporary change, and what is the written limit on how long it may be used?

## Sources
1. Tosco Avon Refinery Petroleum Naphtha Fire (1999) (CSB report, p. 54) - https://www.csb.gov/assets/1/20/Tosco_Final_Report.pdf?13752#page=54
2. Tosco Avon Refinery Petroleum Naphtha Fire (1999) (CSB report, p. 52) - https://www.csb.gov/assets/1/20/Tosco_Final_Report.pdf?13752#page=52
3. BP - Husky Oregon Chemical Release and Fire (2022) (CSB report, p. 55) - https://www.csb.gov/assets/1/20/final_report_-_20241.pdf?17021#page=55
4. BP - Husky Oregon Chemical Release and Fire (2022) (CSB report, p. 124) - https://www.csb.gov/assets/1/20/final_report_-_20241.pdf?17021#page=124
5. BP America (Texas City) Refinery Explosion (2005) (CSB report, p. 258) - https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=258
6. BP America (Texas City) Refinery Explosion (2005) (CSB report, p. 107) - https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=107
7. First Chemical Corp. Reactive Chemical Explosion (2002) (CSB report, p. 17) - https://www.csb.gov/assets/1/20/First_Report.pdf?13794#page=17

_Generated from 12 CSB passages with claude-haiku-5-5. Check every cited page before using this in a PHA._
