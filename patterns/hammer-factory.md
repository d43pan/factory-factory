# Hammer Factory

> A worked example of part 00 failing. Included so you can show it to people.

## 00 · The Hammer Test

- [ ] Same kind of thing many times: you need **one** spice rack.
- [ ] Specifiable: you know exactly what a hammer is. Everybody does.
- [ ] Cheaper as a line: a hammer costs less than this page took to read.

**Result: buy a hammer.**

## 01 · Charter

- **Product:** a spice rack.
- **Customer:** you, and possibly your spices.
- **Unit of output:** one (1) spice rack.
- **Throughput target:** this weekend.
- **Out of scope:** hammer factories, hammer factory factories, and general-purpose tool-building factory factory factories.

## 02 · Raw Materials

- **Sources:** a hardware store.
- **Format:** wood, nails, one hammer.
- **Volume:** one bag.
- **Provenance:** a receipt.

## 03 · Intake

- **Trigger:** you have too many spices on the counter.
- **Work order fields:** "spice rack", wall location.
- **Triage:** none needed.
- **Queue:** you are the queue.

## 04 · Blueprint

- **Spec format:** a sketch on the back of the receipt.
- **Acceptance criteria:** holds spices; stays on the wall.
- **Examples:** the one at your friend's house.
- **Anti-examples:** a hammer factory.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Build | you, holding a hammer | wood, nails | spice rack |

## 06 · Tooling

- **Tools:** a hammer.
- **Instructions:** hit the nail, not the thumb.
- **Models:** the regular kind of hammer.
- **Jigs:** a pencil mark.

## 07 · Foreman

- **Orchestration:** you.
- **Routing:** to the kitchen.
- **Retries:** pull the nail out with the other end of the hammer.
- **Concurrency:** one.

## 08 · Quality Gate

- **Checks:** put a jar on it.
- **Gate owner:** whoever cooks.
- **Reject path:** see 07, Retries.
- **Sampling:** every jar.

## 09 · Shipping Dock

- **Destination:** the wall.
- **Packaging:** none.
- **Release rule:** when it's level.
- **Rollback:** spackle.

## 10 · Ledger

- **Run log:** "built spice rack, Saturday."
- **Cost:** the receipt.
- **Traces:** sawdust.
- **Dashboard:** look at the wall.

## 11 · Feedback Loop

- **Signal:** does it fall down?
- **Return path:** more nails.
- **Cadence:** when it falls down.
- **Regression set:** the jar of paprika that hit the floor.

## 12 · Governor

- **Budget:** one hammer.
- **Rate limits:** your arm.
- **Human approvals:** whoever lives with you, re: holes in the wall.
- **Kill switch:** put the hammer down.
