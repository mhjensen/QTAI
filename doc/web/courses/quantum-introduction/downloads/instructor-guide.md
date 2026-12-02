# Instructor guide: A clear introduction to quantum technologies

Author: Morten Hjorth-Jensen / QTAI. Edition: 1 December 2026.

## Audience and delivery

One day for decision-makers and multidisciplinary teams. No quantum mechanics, linear algebra or programming prerequisite. Keep the mathematical detail and notebook optional. Do not require a quantum-cloud account. Have the PDF slides and workbook available offline.

Each 45-minute block: about 20 minutes of explanation, 10 minutes of prediction and demonstration, 10 minutes of paired exercise, and 5 minutes of discussion. Use the online lessons as the full narrative and the slides as prompts. The mathematical reference slides are backup material, not additional compulsory lectures.

## Opening diagnostic (15 minutes)

Ask participants, without grading: What does a qubit measurement return? Can a quantum computer reveal all answers at once? Does entanglement send a chosen message instantly? What makes a technology useful for your organisation? Keep the answers and revisit them at the end.

## Schedule

- 09:00-09:15: Welcome and diagnostic questions
- 09:15-10:00: What quantum technologies are for
- 10:00-10:45: Qubits, measurement and interference
- 10:45-11:00: Break
- 11:00-11:45: Two qubits and entanglement
- 11:45-12:30: Computing, simulation and hybrid algorithms
- 12:30-13:15: Lunch
- 13:15-14:00: Quantum sensing
- 14:00-14:15: Break
- 14:15-15:00: Noise, hardware and an informed next step
- 15:00-15:30: Capstone feasibility brief
- 15:30-15:45: Exit questions and discussion

## Activities and prompts

1. Landscape: groups classify a computational task and a physical measurement. Require an output and baseline, not just an industry label.
2. Qubits: collect predictions before showing the interference lab. Compare visibility 1 and 0 at zero phase. Emphasise fresh preparation for each shot. No deterministic interpretation of one random outcome.
3. Entanglement: compare the Bell state with the classical 00/11 mixture in Z and X. Ask why the joint pure state and a mixed reduced state are compatible. Do not call this simple model comparison a device-independent Bell test.
4. Computing: ask participants to find a low energy with the slider. Reveal the classical minimiser. Explain why separate X and Z settings are needed. Discuss why finite-shot estimates may fluctuate below the exact ground energy.
5. Sensing: compare fixed repetitions with fixed total time. State that the simple model excludes dead time. Compare one Bell pair with two independent probes under the same qubit and repetition budget. Ask which preparation costs were omitted.
6. Readiness: sort errors into sampling, decoherence, control, readout and calibration. Translate a physical-qubit-count claim into workload-specific questions.

## Capstone rubric (formative, 10 points)

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Clear problem and output | 2 | A testable quantity and intended user |
| Appropriate baseline | 2 | A named alternative and a fair metric |
| Sound quantum mechanism | 2 | Correct connection from resource to output |
| Resource and uncertainty accounting | 2 | Shots/time, noise, preparation and assumptions |
| Decision criterion | 2 | Explicit success threshold and stopping condition |

Score each criterion 0 (absent), 1 (partial) or 2 (specific and defensible). This is a discussion tool, not an accredited assessment or a certification of feasibility. For an invented business case, label numbers as proposed targets, not measured performance.

## Exit discussion (15 minutes)

Repeat the opening questions. A good answer distinguishes amplitudes from samples, pure from product, local uncertainty from global entanglement, and a laboratory result from end-to-end usefulness. Ask every group to name one measurement or calculation that could falsify its preferred proposal.

## Optional technical extension

Use the six-experiment NumPy notebook after the workshop, or replace discussion time only when the group is comfortable with Python. For a first run use the provided seed. Then change the seed and shot count to see statistical variation. The VQE code uses a transparent grid search, not a production optimiser. The notebook verifies the algebra and small examples; it does not benchmark quantum hardware.

## Preparation and accessibility

Open the course overview and follow every download before the session. The main lessons work without JavaScript. The lab requires JavaScript; the workbook contains the same physics and answers. Sliders also accept keyboard input. Use written outcome tables alongside visual plots. No learner tracking or persistent progress storage is implemented.
