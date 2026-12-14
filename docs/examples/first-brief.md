# Pre-HAZOP Incident Brief

**Unit or change:** Adding a bypass around the level control valve on a distillation column bottoms line

## Similar incidents

- **Tosco Avon Refinery, naphtha fire (1999).** Operators ran a naphtha stripper level-control bypass partly open for months, and the change was never put through management-of-change review. The closest match to your change: a bypass around a column level control valve, run in a mode it was not designed for. Not conducting an MOC review for operation of the bypass valve in the partially open position for months at a time resulted in the buildup of semisolid material in the control valve piping and drain lines, as well as erosion/corrosion of the valve seat and disc.[1]

- **BP Husky Oregon chemical release and fire (2022).** The analogy here is a bypass used as an improvised workaround during a level excursion. The overhead accumulator was high on level, and the storage-line control valve was already at maximum. The control valve to Light Virgin Naphtha Storage did have a bypass around it that could only be opened in the field.[2] With only one destination available for naphtha, and the control valve to Light Virgin Naphtha at maximum capacity, the improvised solution by the board operators was to transfer excess Crude 1 Overhead Accumulator Drum level to the bypassed Coker Gas Plant.[3] This was an overhead accumulator, not a bottoms line, so treat it as an analogy only.

- **BP Texas City refinery explosion (2005).** This is a column overfill rather than a bypass case. Its relevance is the level-to-overflow pathway. The increase in average column temperature reduced the density of the hydrocarbon liquid, significantly increasing the liquid level, and the resulting increase in volume from vaporization caused the liquid at the column top to overflow into the vapor line.[4]

- **BP Whiting refinery (2005).** This is also a column overfill, and it shows what happens when level instrumentation fails. A newly installed level transmitter was found to have failed, leading to overfilling the tower while the tower outlet valve was closed.[5] Other pressure indicators on the tower that could have provided additional information on the high level condition were not working.[5]

- **Not relevant to this change.** The Chevron Richmond sidecut pipe rupture (2012) and the Husky Superior explosion (2018) involve piping failure and catalyst/steaming sequences, not bypasses or bottoms level control. The provided passages contain nothing that applies to them here.

## Causes and failed safeguards

- **Missing MOC for bypass operation (Tosco).** The bypass was operated in a partly open position that was never reviewed. API 750 recommends conducting an MOC review for changes in technology that include bypass connections around equipment that is normally in service.[1]
- **Bypass seat leakage (Tosco).** The bypass valve was eroded to such an extent that when closed it leaked at a rate equivalent to a 1.5-inch-diameter hole.[6] Corrosion was aggravated by chlorides: excessive amounts of ammonium chloride in the naphtha intensified the corrosive activity.[6]
- **Field-only bypass with no procedure (Husky Oregon).** Since the bypass could only be opened in the field, there may have been insufficient time available to open the bypass in this case.[2] The CSB could find no operating procedure referencing opening of this bypass.[2]
- **Level instrumentation reliability.** Kister concluded from his review of distillation tower malfunctions that reliable level monitoring is important in preventing high level incidents[5], and redundant level instrumentation extending above the range of the primary column level instruments is valuable for detecting excessive liquid levels[5].
- **Downstream routing of overflow (Husky Oregon).** Opening the naphtha flow control valve to the Coker Gas Plant while the bypass valves were open allowed liquid naphtha to flow into the Coker Gas Plant and then overflow into the Fuel Gas Mix Drum and proceed to furnaces and boilers.[3]

## Questions for the HAZOP team

1. **Tosco: normal-mode bypass.** Will the new bypass ever sit partly open in normal operation, such as for trim, fouling, or a stuck valve? If so, has an MOC review covered that mode, including its effect on bottoms level control and the material in the bypass piping?
2. **Tosco: closed-bypass leakage.** If the bypass seat leaks when closed, what leak rate does the bottoms system tolerate, and what inspection or leak-test interval will verify seat integrity? Could erosion or corrosion from bottoms solids or chlorides degrade the seat?
3. **Husky Oregon: time to act.** If the bypass is manual or field-operated, how long does a bottoms high-level excursion take to reach the next limit? Is the operator able to open the bypass in that time, and is there a written procedure that tells them to do so?
4. **Whiting and Texas City: instrument failure.** If the primary bottoms level transmitter fails while the bypass is in use, what independent high-level indication exists? Is it alarmed and maintained as safety-critical instrumentation?
5. **Whiting: closed outlet valve.** Could a closed or blocked bottoms outlet, combined with the bypass, lead to overfilling? Is the bypass path ever routed in a way that is independent of the outlet valve position?
6. **Husky Oregon: where the liquid goes.** If bottoms liquid is bypassed or overfills, where does it go? Could it reach fuel gas, a flare knockout, or a relief header, and has that path been analyzed?

## Sources
1. Tosco Avon Refinery Petroleum Naphtha Fire (1999) (CSB report, p. 54) - https://www.csb.gov/assets/1/20/Tosco_Final_Report.pdf?13752#page=54
2. BP - Husky Oregon Chemical Release and Fire (2022) (CSB report, p. 55) - https://www.csb.gov/assets/1/20/final_report_-_20241.pdf?17021#page=55
3. BP - Husky Oregon Chemical Release and Fire (2022) (CSB report, p. 124) - https://www.csb.gov/assets/1/20/final_report_-_20241.pdf?17021#page=124
4. BP America (Texas City) Refinery Explosion (2005) (CSB report, p. 59) - https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=59
5. BP America (Texas City) Refinery Explosion (2005) (CSB report, p. 107) - https://www.csb.gov/assets/1/20/CSBFinalReportBP.pdf?13841#page=107
6. Tosco Avon Refinery Petroleum Naphtha Fire (1999) (CSB report, p. 52) - https://www.csb.gov/assets/1/20/Tosco_Final_Report.pdf?13752#page=52

_Generated from 12 CSB passages with claude-haiku-5-5. Check every cited page before using this in a PHA._
