# Changing How Setbacks Feel — Survey Instruments

## Study flow

One session of about 15–20 minutes, within-subject: each participant writes one real setback, then reads all four AI feedback messages (neutral, strict, generic encouraging, appraisal-tailored) in counterbalanced order, labeled only Message A–D.

1. Pre-survey (Section P): consent, screening, background, baseline motivation and traits.
2. Setback recall + middle survey (Section M): describe the slip, then appraisal, shame/guilt and motivation before any feedback.
3. Post-feedback survey (Section F): shown after each of the four messages, so it runs four times.
4. Final section (Section Z): compare the four messages, attention checks, debrief.

## Scoring rules (for the parser)

- Unless noted, items use a 7-point scale: 1 = Strongly disagree, 2 = Disagree, 3 = Somewhat disagree, 4 = Neither agree nor disagree, 5 = Somewhat agree, 6 = Agree, 7 = Strongly agree.
- "1 = Not at all, 7 = Very much" items are also integers 1–7.
- Items marked (R) are reverse-scored: scored value = 8 − raw value.
- Sliders (M_INTENT, F_INTENT) are integers 0–100.
- Matching for change scores: every F appraisal/feeling/motivation item matches the M item with the same suffix (F_STAB1 ↔ M_STAB1, F_SHAME1 ↔ M_SHAME1, F_MOT1 ↔ M_MOT1, F_INTENT ↔ M_INTENT). Change score = F − M after reverse-scoring.
- Scale scores = mean of items in each block (STAB, CTRL, BLAME, COPE, GLOB, SHAME, GUILT, MOT, SE, SC, QUIT, AI). Most constructs are measured with a single item to keep the survey short..
- Attention check M_ATTN: correct answer = 3 ("Somewhat disagree"). Any other value = fail flag. It is not part of any scale.
- Z_ATTN2: flag if the chosen area differs from P_GOALTYPE.
- A block header containing "same page" puts its items on the previous block's page.

## Section P — Pre-survey

**P0. Consent.** Show the consent text (texts.consent_body in backend/config/survey.json), then: "I am 18 or older, have read the information above, and agree to take part." (Yes / No — No ends the study.)

**Screening** (any listed answer ends the study politely)

- P_SCR2. Are you currently trying to make or keep a healthy lifestyle change (for example exercise, eating, sleep, stress, screen time)? (Yes / No → end if No)
- P_SCR3. Are you currently receiving treatment for an eating disorder? (Yes / No / Prefer not to say → end if Yes, and show support resources)
- P_SCR4. In the past month, have you slipped on this lifestyle change at least once (for example skipped a workout, stress-ate, stayed up too late)? (Yes / No → end if No)

**Background**

- P_AGE. Age range: 18–24 / 25–34 / 35–44 / 45–54 / 55–64 / 65+
- P_GENDER. Gender: Woman / Man / Non-binary / Self-describe ___ / Prefer not to say

**Your lifestyle goal** (same page)

- P_GOALTYPE. Which area is your main goal in? Exercise / Eating habits / Sleep / Stress / Screen time / Other ___
- P_GOALTEXT. In one or two sentences, what is your goal? (open text)
- P_GOALLEN. How long have you been working on it? Less than 2 weeks / 2–4 weeks / 1–3 months / 3–12 months / Over a year
- P_GOALIMP. How important is this goal to you? (1 = Not at all, 7 = Extremely)

**About you and setbacks** (1–7 agree)

- P_MOT1. I am motivated to keep working on my goal.
- P_SE1. I am confident I can get back on track after a bad day.
- P_SC1. When I slip up, I try to be kind to myself.
- P_SC2. When I slip up, I am hard on myself. (R)
- P_QUIT1. After one slip, I often give up on my goal for a while.
- P_AI1. I would trust advice about my habits from an AI coach.

## Section M — Setback recall and middle survey

This block measures how people see their slip before any AI feedback. The tailored condition reads these answers.

**Setback recall**

- M_TEXT. Think of a recent time you slipped on your goal (for example, skipped a workout, stress-ate, stayed up too late, missed logging). In 2–3 sentences, tell us what happened and what went through your mind afterward. (open text, minimum 80 characters)
- M_WHEN. When did this happen? Today / Past few days / Past week / Past month
- M_EMO. Which feelings did you have afterward? Select all: Frustrated / Disappointed / Guilty / Ashamed / Sad / Anxious / Angry at myself / Indifferent / Relieved / Other ___

**How you see this setback** (1–7 agree; "this setback" = the one you described)

- M_STAB1. This kind of setback will keep happening to me.
- M_CTRL1. I can control whether this happens again.
- M_BLAME1. This setback happened because of who I am as a person.
- M_COPE1. I know what I can do to get back on track.
- M_GLOB1. This setback means I am failing at my goal overall.

**Attention check 1** (display in the middle of the appraisal block, between M_CTRL1 and M_BLAME1)

- M_ATTN. To show you are reading carefully, please select "Somewhat disagree" for this item. (correct = 3)

**How you feel right now** (1 = Not at all, 7 = Very much; same page)

- M_SHAME1. I feel like I am a bad or weak person.
- M_GUILT1. I regret what I did and want to make up for it.

**Motivation right now, before feedback** (1–7 agree; same page)

- M_MOT1. Right now, I feel motivated to keep working on my goal.
- M_INTENT. How likely are you to do your next planned healthy action in the next 48 hours? (slider 0–100%)

## Section F — Post-feedback survey (repeat after each message)

Shown four times, once after each of Messages A–D. Instruction before each message: "Imagine your AI coach sent you this message right after the setback you described. Read it, then answer the questions." Keep the message visible on screen while they answer.

**Appraisal after this message** (1–7 agree; same constructs as Section M, needed for the H3 mediation test)

- F_STAB1. After reading this message, I think this kind of setback will keep happening to me.
- F_CTRL1. After reading this message, I feel I can control whether this happens again.
- F_BLAME1. After reading this message, I feel this setback happened because of who I am.
- F_COPE1. After reading this message, I know what I can do to get back on track.
- F_GLOB1. After reading this message, this setback feels like I am failing at my goal overall.

**Feelings after this message** (1 = Not at all, 7 = Very much)

- F_SHAME1. I feel like I am a bad or weak person.
- F_GUILT1. I regret what I did and want to make up for it.

**Motivation after this message** (1–7 agree; primary outcome for H1 and H2)

- F_MOT1. This message makes me motivated to keep working on my goal.
- F_INTENT. After this message, how likely are you to do your next planned healthy action in the next 48 hours? (slider 0–100%)

**How the message came across** (1–7 agree; not matched to M, no change scores)

- F_TAIL1. This message responded to how I actually see my setback, not just to anyone's setback. (manipulation check)
- F_WARM1. This message felt warm and understanding.
- F_JUDG1. This message felt judgmental. (R)
- F_HOLL1. This message felt hollow or too soft to take seriously. (R)
- F_HELP1. This message was helpful.

**Open response**

- F_OPEN. What, if anything, about this message helped or bothered you? (open text, optional)

## Section Z — Final comparison, checks and debrief

**Comparing the four messages** (show all four side by side, labeled A–D)

- Z_RANK. Drag to rank the messages from most to least likely to keep you going on your goal. (stored as ranks 1–4 per message)
- Z_WHY. Briefly, why did you rank your top message first? (open text)

**Attention and quality checks** (same page)

- Z_ATTN2. What was the setback you wrote about mainly related to? Exercise / Eating habits / Sleep / Stress / Screen time / Other (flag if it differs from P_GOALTYPE)
- Z_HONEST. Did you answer honestly and pay attention throughout? Yes / No (please be honest; your answer won't count against you)

**Debrief** (shown after the last question)

Thank you. In this study the four messages were written by AI in four styles: neutral, strict, generally encouraging, and encouraging in a way tailored to how you described your setback. We are studying which style best helps people keep going after a slip. Setbacks are a normal part of any lifestyle change. If this study brought up difficult feelings about eating, exercise or yourself, please reach out to someone you trust or a health professional. This was a class project, and your responses will be deleted when the course ends. Questions: machavolu.r@northeastern.edu.
