# Engineering notes from the arena

## A complete path can still leave the last hunter stranded

**Observation.** Validation seed 13004 timed out after three crystals. Bastion kept trying to reach the southwest objective. The nearest broadly sampled surface was 5.64 m above the actor. A crate left a 25 cm gap against the cave wall.

**Decision.** Check starting elevation and movement progress as well as the destination. The later player closes the crate gap at runtime and tries to walk off problematic terrain after a stall. It leaves the authored scene intact. Physical recovery takes longer than teleporting but preserves combat positioning.

**Evidence.** Six controlled cave and ledge attempts failed before the changes. All six reached their destinations in the focused retest. A separate cave rescue reached 1.79 m. These cases cannot establish global navigation reliability. The original timeouts stay in the data.

## How much should one successful attack matter?

**Observation.** At the end of training, 41 of 125 Q entries had two visits or fewer. A noisy entry could overrule a good positioning heuristic.

**Decision.** Discount sparse estimates, keep hard action masks, and compare the same eligible set with and without the learned term. This sacrifices early responsiveness in exchange for a bounded influence.

**Evidence.** The selected checkpoint changed 79 non-exploration choices with Q in 20 held-out matches. It won five. A score change shows the mechanism worked, yet the evaluation does not establish better play. A future study could separate action quality from the long-horizon objective reward.

## A successful heal can be almost worthless

**Observation.** In the trained D group, 13 trips produced three arrivals and one successful Life activation. Only two HP were restored. Natural recovery can leave little missing health after a long trip.

**Decision.** Route selection considers upper and lower approaches. Instrument trips, arrivals, channels and effective HP independently. A controlled Windows check restored 350 HP and separately verified cancellation. That proves feasibility under the selected conditions.

**Trade-off.** Retreat exposes the boss to interruption and consumes time. Measuring net gain relative to natural healing and lost attack opportunities would give a stronger signal than counting activations.

## An accurate forecast might change nothing

The boss judged 166 forecasts in the trained D group. Its 97 correct calls tied the dominant-direction baseline. Removing only the prediction score changed zero selected skills. The forecast can also affect aim before the lock. A stronger test would log the same decision with alternate geometry and evaluate those variants on new seeds. Reducing confidence thresholds merely to increase coverage would confound the comparison.
