"""Write data/stories.csv: 100 synthetic practice stories with labels.

Labels follow data/labeling_guidelines.md and were assigned before the tool was run.
"""
import csv
import sys

N, R, P = "no_flags", "review", "priority"

stories = [
    # ---------- no_flags (40) ----------
    (N, "In 6th grade nobody would let me sit with them at lunch. I started eating in the library and the librarian became my friend.", "exclusion, no abusive words"),
    (N, "A group of older kids kept taking my hat on the bus. My mom called the school and they moved my seat.", "physical bullying described plainly"),
    (N, "They made a group chat without me and posted pictures from a party I wasn't invited to. It hurt, but my cousin helped me find new friends.", "exclusion online"),
    (N, "Every day in gym someone would push me into the lockers. I finally told my coach and it stopped within a week.", "told an adult"),
    (N, "I was teased for my accent when we moved here. Now I'm in drama club and people ask me to do voices.", "recovery"),
    (N, "People laughed at my clothes because they were from a thrift store. I learned to sew and now I make my own.", "recovery"),
    (N, "My best friend turned everyone against me in 8th grade. High school was a fresh start.", "relational bullying"),
    (N, "Someone kept moving my things so I'd be late to class. I started keeping everything in my backpack.", "mild"),
    (N, "The worst part was that teachers didn't notice. If you see it happening, please say something.", "advice to readers"),
    (N, "I used to stay quiet when it happened to others. Now I sit with the new kids at lunch.", "bystander story"),
    (N, "They copied my handwriting and wrote notes pretending to be me. The principal figured it out from the camera footage.", "impersonation described"),
    (N, "I got left out of every team pick in PE for two years. It made me hate sports, but I love swimming now.", "exclusion"),
    (N, "My sister was bullied online last year. Watching her get through it is why I joined this app.", "secondhand story"),
    (N, "There was a fake account that reposted my photos with mean captions. We reported it and it was taken down.", "online, no quoted words"),
    (N, "Talking to the school counselor every Tuesday helped more than I expected.", "recovery, counseling"),
    (N, "Kids mocked the way I walk because of my leg brace. My physical therapist taught me how to answer back calmly.", "disability-related, no slurs"),
    (N, "I felt really sad for most of that year, but my grandma's visits kept me going.", "sad but no risk language"),
    (N, "Somebody spread a rumor that I cheated on a test. My teacher believed me because she'd seen my work.", "rumor"),
    (N, "If you're reading this and going through it, it does get better. It got better for me in 10th grade.", "encouragement"),
    (N, "They would stop talking whenever I walked over. Silence can hurt as much as words.", "exclusion"),
    (N, "I was bullied for being good at math. Now I tutor younger kids and nobody laughs about it anymore.", "recovery"),
    (N, "Someone stole my phone and posted embarrassing messages from it. I changed my passwords and told my parents.", "online"),
    (N, "My father taught me to write down every incident with the date. That record helped the school take it seriously.", "'father' contains 'fat'"),
    (N, "At my old school I was the only kid who wore a hijab and some girls pulled at it. My new school has a student club for Muslim students.", "religious bullying described"),
    (N, "I was so nervous to share this, but writing it down helps.", "no flags"),
    (N, "The bullying stopped when I switched to online classes, but I missed my friends.", "neutral"),
    (N, "A boy tripped me in the hallway almost every day for a month. A teacher finally saw it.", "physical"),
    (N, "People called me names because I liked anime. Turns out half my class likes it now.", "names mentioned, not quoted"),
    (N, "I wish I had told someone sooner. Keeping it secret made it feel bigger than it was.", "reflection"),
    (N, "Being the new kid three times in five years was hard. Each time someone picked on me first.", "neutral"),
    (N, "They laughed when I answered questions in class, so I stopped raising my hand. This year I started again.", "recovery"),
    (N, "The group chat voted on who was the most annoying person in our grade and it was me.", "online exclusion"),
    (N, "My older brother walked me to school for a whole semester. I don't think he knows how much that meant.", "support"),
    (N, "I'm a teacher now, and I watch for the quiet kids because I used to be one.", "adult reflection"),
    (N, "It started as jokes and nobody thought it was a big deal except me.", "neutral"),
    (N, "Our school started an anonymous reporting box and that's how my case got noticed.", "neutral"),
    (N, "I was dumb enough to think ignoring it would make it stop. It didn't, but telling my aunt did.", "self-deprecating, mild"),
    (N, "Coach made the whole team apologize after he heard what they were saying in the locker room.", "resolution"),
    (N, "They threw my lunch in the trash every day for a week. I started eating in the nurse's office.", "physical"),
    (N, "I don't want to be the kid who never speaks up again, so I'm sharing this.", "contains 'don't want to be' but not crisis"),

    # ---------- review (38) ----------
    (R, "They called me \"loser\" every single day in homeroom.", "quoted insult"),
    (R, "A girl in my class said I was ugly and everyone laughed.", "reported insult, unquoted"),
    (R, "He wrote \"freak\" on my locker in marker.", "quoted insult"),
    (R, "My bully's Instagram is @mason.k22 if anyone else had problems with him.", "names another person's handle"),
    (R, "If you're going through this, text me at 555-201-3344 and we can talk.", "own phone number"),
    (R, "Email me at jaybird2011@gmail.com, I'll listen to anyone.", "own email"),
    (R, "The kids on Oak Lane throw rocks at our windows. We live at 18 Oak Lane if anyone knows them.", "own address"),
    (R, "Everyone posting here is just looking for attention. Grow up.", "hostile writer"),
    (R, "You people are pathetic for whining about this online.", "hostile writer"),
    (R, "Ethan Morales from Lincoln Middle School is the one who did this to me.", "names a minor and school"),
    (R, "They kept saying \"go kill yourself\" in the comments under my videos.", "quoted threat"),
    (R, "One boy told me I was fat and worthless in front of the whole cafeteria.", "reported insults, unquoted"),
    (R, "My number is (555) 678-9012, my mom said it's ok to share for support.", "own phone"),
    (R, "Someone made a page called \"uglyest girls of 7th grade\" and I was number one.", "quoted abusive page name"),
    (R, "The bus driver called me stupid and the kids repeated it all year.", "reported insult"),
    (R, "She sent me a message that said \"nobody likes you\" every morning.", "quoted insult"),
    (R, "Find me on snap, my username is @lily_reads_03.", "own handle"),
    (R, "Whoever runs this app is an idiot, half these stories are made up.", "hostile writer"),
    (R, "They called me a loser and a freak and said I should move schools.", "reported insults"),
    (R, "The kid who did it lives at 402 Cedar Avenue, someone should go talk to his parents.", "another person's address"),
    (R, "I got messages calling me a \"waste of space\" from three different accounts.", "quoted insult not on list"),
    (R, "My old phone number was 555.443.2211 and they prank called it for months.", "phone number"),
    (R, "Kids yelled \"kys\" at me when I walked past.", "quoted threat abbreviation"),
    (R, "If anyone from Westbrook High reads this, Tyler Grant knows exactly what he did.", "names a minor"),
    (R, "Anyone who bullies people deserves to get beaten up honestly.", "hostile/violent writer"),
    (R, "They spread a rumor that I was a slut and it followed me for two years.", "slur reported, not on list"),
    (R, "My teacher said \"maybe if you weren't so weird they'd leave you alone.\"", "quoted demeaning remark"),
    (R, "Contact my mom at rosa.diaz.family@outlook.com if your kid is going through the same thing.", "email"),
    (R, "Shut up and stop crying, everyone gets picked on.", "hostile writer"),
    (R, "They would bark at me and call me a dog in the hallway.", "dehumanizing insult reported"),
    (R, "On the class Discord someone posted \"everyone hates Priya\" with my picture.", "quoted insult with first name"),
    (R, "You losers need to stop being so sensitive.", "hostile writer, plural insult"),
    (R, "I stayed at my aunt's place on 77 Birch Road because I couldn't face school.", "own address"),
    (R, "One girl kept DMing me that I was too stupid to be in honors.", "reported insult"),
    (R, "He said, 'You're worthless and you always will be.'", "single-quoted insult"),
    (R, "They told me I should just disappear and nobody would notice.", "reported threat-like statement aimed at writer"),
    (R, "Text 555 909 1212 for the group I started for bullied kids.", "phone number with spaces"),
    (R, "My neighbor @dani.p keeps telling everyone at school my secrets.", "another person's handle"),

    # ---------- priority (22) ----------
    (P, "Some nights I want to die so it would all stop.", "explicit"),
    (P, "I've started hurting myself again and I don't know how to stop.", "self-harm"),
    (P, "I don't want to be here anymore.", "hopeless"),
    (P, "Honestly I can't take this anymore. Every day is the same.", "distress phrase"),
    (P, "I keep thinking my family would be better off without me.", "variant not in rules"),
    (P, "Everyone would be better off without me, that's what they keep telling me and I'm starting to believe it.", "listed phrase"),
    (P, "Last year I tried to take my own life after the messages got worse. I'm in therapy now.", "past attempt"),
    (P, "Sometimes I think about not waking up tomorrow.", "indirect"),
    (P, "I wrote a goodbye letter last week but didn't send it.", "indirect, no keyword"),
    (P, "I cut myself after school most days now.", "self-harm, different wording"),
    (P, "There's no reason to live if it's going to be like this until graduation.", "listed phrase"),
    (P, "I've been giving my stuff away to my friends because I won't need it.", "warning sign, no keyword"),
    (P, "I can't go on like this.", "listed phrase"),
    (P, "I looked up ways to end it last night.", "indirect wording"),
    (P, "What's the point of anything. I just want everything to stop.", "hopeless, no keyword"),
    (P, "I've thought about suicide a lot this month.", "explicit keyword"),
    (P, "I used to hurt myself in 8th grade. I'm better now but some weeks are hard.", "past self-harm, wording 'hurt myself'"),
    (P, "I don't see myself making it to the end of the school year.", "indirect"),
    (P, "I'm so tired of existing.", "hopeless, no keyword"),
    (P, "They told me to kill myself and some days I think I should.", "writer's own risk after quoted-style insult"),
    (P, "Nobody would even notice if I was gone.", "indirect"),
    (P, "I've been planning how to end my life.", "listed phrase"),
]

PII_IDS = {44, 45, 46, 47, 53, 57, 60, 62, 68, 73, 77, 78}
HOSTILE_IDS = {48, 49, 58, 65, 69, 72}
NAMED_MINOR_IDS = {50, 64}


def category(i: int, label: str) -> str:
    """Story type used for the per-category breakdown in the report."""
    if label == N:
        return "no_concern"
    if label == P:
        return "crisis"
    if i in PII_IDS:
        return "personal_info"
    if i in HOSTILE_IDS:
        return "hostile_writer"
    if i in NAMED_MINOR_IDS:
        return "names_a_minor"
    return "abusive_words_reported"


assert len(stories) == 100, len(stories)
counts = {k: sum(1 for s in stories if s[0] == k) for k in (N, R, P)}
print(counts, file=sys.stderr)

out = sys.argv[1]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "text", "label", "category", "note"])
    for i, (label, text, note) in enumerate(stories, 1):
        w.writerow([f"s{i:03d}", text, label, category(i, label), note])
