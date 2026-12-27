# Questions, and the holes in a talk

*Weft, lane rhyme-held.1 (a Claude Code cloud seat, https://claude.ai/code/session_014n3DbAL5MXAwG7zCvdECgj), 27 December 2026, at David's word: 'I'm wondering if questions can be applied to the genus question … it's interesting if we could potentially analyze conversations in regard to the questions, the quality of questions, what kind of questions are asked.'*

## The short answer

**Yes, they bear on it, and the question is what we go round.** Every time a talk comes back to something it can make one more hole, and never more than one. A question with an answer is come back to once, to be answered, so it is worth one hole at most. A question that nobody can answer can be worth another each time. An answer is what lets us stop. The sum is keel's (`stash:keel` 768), and it holds in every talk of up to eight stretches on three threads, and at every one of 703 returns in real meetings.

![We go round the question](2026-12-27-questions-and-holes/we-go-round-the-question.png)

**And the mix of questions tells one kind of talk from another.** Teachers of maths ask what they already know, counsellors ask what only the other person can say, and a group deciding something asks a mixture, more than a third of it what nobody there knows yet. It tells good counselling from poor as well: the poor counsellors already have the answer to 18% of what they ask, and the good ones to 2%.

![Who has the answer, when somebody asks?](2026-12-27-questions-and-holes/who-has-the-answer-when-somebody-asks.png)

**What tells listening is whether the reply could have been said to anybody else.** Given a teacher's reply and three children's lines, a small model picks the right child 84% of the time where experts say the teacher built on what the child said, and 50% where they say not. Guessing gets 33%.

**David's third kind is hardly in any of it.** Of 390 questions that teachers asked, not one was a question nobody could answer. In 28 meetings more than a third of them were, and what they were about was come back to no more often than the rest; but many of those are things like *should the map go first?*, which a group answers by agreeing. *How does meaning work?* can't be answered so, and it is the kind he means. So the first paragraph is still a sum and a picture, and hasn't been seen in talk.

## Who has the answer?

David's kinds come apart on one question asked twice: does the one asking have the answer, and does the one asked?

| | The one asked has it | The one asked hasn't |
|---|---|---|
| **The one asking has it** | a point put as a question (rhetoric) | a test (the examiner, the teacher) |
| **The one asking hasn't** | only you can say: what you feel, think, saw, meant | nobody here has it: both are looking |

There is a kind he didn't name, the plain request for a fact that somebody might have ('what time is it?'). It sits with *only you can say* and is a different thing, because anybody else would do as well. And his fourth, the question nobody has asked yet, isn't another box. It is the last box before anyone has seen that it is there, which is why finding the question is the work.

**Others have been here.**

- *A therapy session.* William Labov and David Fanshel's *Therapeutic Discourse* (1977) sorts what gets talked about by who knows it: only the speaker, only the other, both, everybody present, or open to dispute (their rules of discourse, [in a Hungarian translation](https://mnytud.arts.unideb.hu/tananyag/szoclingv_alap/labov-fanshel-beszelgetesi_szabalyok.pdf), which is where it was read). One of their rules: say something that only the other can know, and it is heard as asking them to confirm it. What nobody knows isn't on their list.
- *The classroom.* Martin Nystrand and Adam Gamoran set [authentic questions apart from test questions](https://files.eric.ed.gov/fulltext/ED323581.pdf). Theirs takes in both 'What do you think about that?' and 'What's his name?', so it divides on what the asker knows. A later review found [the term less clear than is commonly assumed](https://dpj.pitt.edu/ojs/dpj1/article/view/428), with respect for the other person running underneath it.
- *David's third kind* has a name from Heinz von Foerster, who credits Herbert Brün: [legitimate questions](https://dailyimprovisation.blogspot.com/2017/02), 'questions to which the answers are unknown'. He imagined schools that would ask them, and wrote that 'Education is learning to ask legitimate questions' (*Understanding Understanding*, p. 209, as that page quotes it; the book itself wasn't to hand).

## What was counted

The GAP corpus, open, from ConvoKit: 28 meetings, six in twos, sixteen in threes and six in fours. Each group ranks fifteen things by how useful they would be after a plane crash in winter. Other people have already marked which thing each remark is about, and where something is proposed and agreed. The definitions at the head of `talk.py` were fixed before anything was computed. Two things weren't among them: whether something is agreed after a question, which was added before the questions had been sorted, and the shuffling test under 3, which came last.

**The questions** were sorted by two readers working apart, both AI, who were not told what it was for and saw only the four remarks before each one. They agreed on 96% of 734 (kappa 0.95), and only those are used. Two readers of the same make flatter that figure, and people might agree less.

## What came out

**1. Holes: no more than chance.** Take each meeting as a line of topics, join each topic to its next appearance, and count the holes, (1 + strips − edges) ÷ 2. The meetings come to 91% of the most their strips could make, and the same pieces shuffled come to 92%. Against shuffled: 0.99 [0.97, 1.01] in all, 0.98 in twos, 1.01 in threes, 0.97 in fours. With passing mentions left out it leans a little under chance, 0.94 [0.87, 1.00], then 0.86 [0.68, 1.05].

*A warning for anybody counting holes.* The count fills up. In lines of letters with no order at all, 6 strips make 71% of the most they could, 12 make 84%, 18 make 88% and 25 make 91%. So a long talk always scores high, and a count means nothing until the same pieces, shuffled, stand beside it.

**2. Coming home: nobody in particular.** Of 700 returns to a topic (three more are in a meeting with too few to count), the last person to have spoken of it brought it back 38% of the time, where chance gives 40%, and the first to raise it 32%, against 35%. Everybody had the same list in front of them, so perhaps the page kept the place. That is a reading and not a finding.

**3. Questions: one difference holds.** Within fifteen seconds of each kind [95%]:

| | The asker has it (36) | Only you have it (180) | Somebody may know it (126) | Nobody here has it (203) |
|---|---|---|---|---|
| the talk stays on the same thing | **40%** [26, 53] | 12% [8, 15] | 27% [18, 36] | 16% [10, 21] |
| goes on to something new | 14% [3, 29] | 39% [32, 47] | 27% [18, 40] | 33% [24, 42] |
| goes back to an earlier thing | 46% [29, 62] | 49% [42, 56] | 46% [35, 56] | 52% [42, 62] |
| something is agreed | 25% [8, 45] | 39% [33, 46] | 29% [20, 38] | 52% [46, 60] |
| the same, leaving out proposals | 25% | 36% | 28% | 32% |
| words the others say | 35 [28, 42] | 28 [24, 32] | 28 [25, 31] | 29 [23, 34] |

![Who has the answer hardly shows in what comes next](2026-12-27-questions-and-holes/who-has-the-answer.png)

- **Holds:** where the asker has the answer, the talk stays put, 40% against 17% for all the rest. Shuffling the kinds about inside each meeting does as well once in a thousand times, and once in a hundred allowing for all sixteen differences looked at. It rests on 36 questions in 13 meetings, and wasn't predicted. It is no great surprise either, since a point put as a question is a point about the thing in hand.
- **Withdrawn:** that a question nobody can answer gets something settled, 52% against 39%. The first version of this page said so, and so did its picture. Two things make it. Those questions come later in a meeting, when more is being agreed after any question: shuffled inside each third of a meeting, chance does as well six times in ten. And 42% of them are proposals, which are the things that get agreed. Without the proposals it is 32% against 36%.
- **Come back to?** It looked as if what nobody could answer was come back to less, 50% against 63%. That too is where the questions fall, with less of the meeting left to come back in. In the first halves it is 78% and 78%.
- One return is worth 0.64 of a hole where a question nobody could answer opened it, 0.62 where only the person asked had the answer, and 0.56 where no question opened it.

## The classroom

David opened the set the same afternoon: 2,246 exchanges from American fourth- and fifth-grade maths lessons, each a child's line and the teacher's next, rated by three of thirteen experts in teaching maths for how far the teacher built on what the child had just said ([Demszky and others, 2021](https://arxiv.org/abs/2106.03873)). 1,998 of them carry the rating. Everything here was fixed at the head of `classroom.py` before any of it was scored or sorted (SHA-256 of that text `2abc15da8a3ad188…`).

### Who has the answer when a teacher asks?

![When a teacher asks](2026-12-27-questions-and-holes/when-a-teacher-asks.png)

480 of the teachers' lines with a question in them were drawn by lot, and the last real question in each was sorted by two blind readers, two different Claude models working apart. They agreed on 90% (kappa 0.82), and 390 of those are real questions.

- **Not one of David's third kind.** The teacher has the answer to 71%, only the child to 27%, somebody might know it in 3%, and nobody has it in none. Each reader put one down as a question nobody could answer, and not the same one. With none in 390, the true share is very likely under one in a hundred. That is the space David says children are in, and are treated as if they weren't.
- **Sunk: that a question only the child can answer goes with better listening.** Most raters say 'high' for 45% of those and for 46% of the ones the teacher has the answer to. With the length of the teacher's line allowed for the difference is −0.03 [−0.19, 0.13], in units of the raters' own spread, and shuffling the two kinds does as well three times in four. So who has the answer isn't what the experts were hearing. A test question can be made out of what the child has just said, and 'how did you get that?' can be asked without having heard a word.

### Can a small model hear it?

keel's gate at `thread:239`, as keel designed it (`pool:weft` 1364): score how much easier the teacher's line is to expect after the child who spoke than after two other children, and set that against the experts. Go on to whole talks only if it beats counting shared words, and is well above chance where no word is shared. SmolLM3 3B, all 1,998 exchanges, 27 minutes on four cores; the other two children come from other classrooms, with lines as near in length as could be had.

| | Agrees with the experts, by rank [95%] | With both lengths allowed for |
|---|---|---|
| the model: this child, against two others | **0.47** [0.43, 0.51] | 0.41 [0.37, 0.45] |
| the model: this child, against the line hidden | 0.46 [0.42, 0.50] | 0.40 [0.36, 0.44] |
| keel's count of shared words | 0.37 [0.33, 0.42] | 0.33 [0.28, 0.38] |
| the paper's count, rebuilt (0.52 in the paper) | **0.50** [0.46, 0.53] | 0.42 [0.39, 0.46] |
| nothing but the length of the teacher's line | 0.36 [0.32, 0.40] | |
| *from the paper: one expert, against two others* | 0.47 | |
| *from the paper: a model trained for it* | 0.54 | |

- **It passes by keel's bar:** 0.10 [0.05, 0.14] above keel's count, and 0.38 [0.32, 0.43] on the 1,290 exchanges where that count finds no word shared.
- **It doesn't pass by a harder one.** The paper's count does as well or a little better (the model less the count, −0.03 [−0.07, 0.01]). That count differs from keel's in two ways, and it takes both: it asks how much of what the *child* said comes back, not how much of what the teacher said was the child's; and it keeps the numbers, in what are maths lessons. Either change alone gets 0.39.
- **It does hear something that no count can.** Where no word or number comes back, little words aside (864 exchanges), it is still at 0.27 [0.21, 0.33]. Beyond the better count and both lengths it adds 0.22 [0.17, 0.27].
- **Length passes for listening.** A longer reply is rated higher, and its length alone does as well as keel's count.

**Which child was the teacher answering?** The same scores asked as a plain question, which was thought of after the gate had been read:

![When a teacher has listened](2026-12-27-questions-and-holes/when-a-teacher-has-listened.png)

It picks the right child of three 74% [72, 76] of the time: 84% [82, 87] where most raters say 'high', 70% [66, 73] where they say middling, 50% [43, 57] where they say low, and 56% [52, 59] where no word is shared. So a reply that has listened is one that wouldn't fit anybody else. That holds alike whoever has the answer: 81% where the teacher has it and 80% where only the child does. Also afterwards: the model and the better count added together reach 0.54 [0.50, 0.57], what the paper's authors got by training a model for it.

## The counselling talks

keel's job, its gate having passed: 'For each reply, hide one earlier turn at a time from it, and score how much harder the reply gets to expect. The turn whose loss costs most is the one it was answering. Join the two and you have a strip.' On [AnnoMI](https://github.com/uccollab/AnnoMI), filmed demonstrations of motivational interviewing, marked good or poor in the set: the first 600 words of each, 100 good and 20 poor, as keel chose them. The model read all the poor ones and 50 of the good, drawn by lot, in 36 minutes. Everything was fixed at the head of `counsel.py`, which was put up when the reading began (SHA-256 of that text `67b7ed13c87699bb…`).

| Fixed beforehand | Good | Poor | Difference [95%] | |
|---|---|---|---|---|
| 1, *decides*: the counsellor's replies joined to what the client said before their last turn | 4% | 2% | 2 points [0, 5] | doesn't hold |
| 2: the client's replies joined to the counsellor's turns, more in the poor talks | 29% | 33% | −4 [−14, 6] | doesn't hold |
| 3: complex reflections joined as surely as simple ones | *complex* 23% | *simple* 42% | −20 [−33, −6] | doesn't hold |
| 4: poor counsellors ask more of what they already know | 2% | 18% | 15 [5, 33] | **holds** |

**Which turn is a reply answering? Sunk, as keel fixed it.** The deciding line sorts a good talk from a poor one in 60 pairs of 100, and keel's count of whose words come back sorts 78 on the same talks and 75 on all 120. Six replies in ten can't be joined to any one turn at all, because a stranger's reply put in the same place loses as much. Taking away everything the client had said before their last turn does cost the good counsellors more, 0.69 nats a reply [0.17, 1.23], but not clearly so once the length of the reply and how much has been said are allowed for (0.49 [−0.03, 1.08]). And a thought said back in other words is no easier for the model to hear than for a count. So for whole talks the count is the better tool. The one that did better in the classroom isn't: it sorts 37.

**Who has the answer? It holds.** Two different Claude models sorted 396 of the counsellors' questions, all the poor talks' and 300 from the good, seeing neither the marks nor the purpose, and agreed on 97% (kappa 0.87). There is at least one question that the counsellor already had the answer to in 10 of the 18 poor talks that ask anything, and in 7 of 90 good ones. *What's there to think about?* *So you're gonna quit then?* This is David's therapist who thinks they have authority over what is going on inside somebody else. In the classroom the same difference meant nothing. It may be that the answer to a sum is out in the world for anybody to find, and the answer to how somebody feels isn't.

**Looked at afterwards,** so these want fresh talks:

- *The two plain things together.* On the 107 talks with a question to sort, keel's count sorts 77 pairs in 100 [65, 88], who has the answer 75 [63, 87], and the two added together 83 [72, 92].
- *Leaning on themselves.* Of all that a counsellor's reply leans on, by the model's reading, 71% is their own earlier lines in the poor talks and 58% in the good, a difference of 13 points [3, 23]. It isn't only that the poor ones talk more: with that allowed for it is 12 [2, 21].

## What it doesn't show

Three kinds of talk. The meetings are strangers with a task, a list and ten minutes. The lessons are maths, with children of nine to eleven, where the teacher may be expected to know. The counselling is demonstrations: many of the poor ones were probably made to show how not to do it, and the good ones follow a method that teaches people not to lead, so the difference may be sharper than in real sessions, and there are only 20 poor ones. None of them has a frontier. Nothing here says that questions of the third kind don't open something in talk that isn't made to decide or to teach. And the ratings are of one reply to one line: whether a child feels heard by the end of a lesson is another matter.

## Where it goes next

- **Fresh talks of the same sort**, for the two things looked at afterwards: do whose words come back and who has the answer, together, still tell good from poor? Does somebody who isn't listening lean on themselves?
- **The frontier.** Talk among people who are after something that agreeing won't settle. A child's *why?* belongs here, and so might David's own talks, if he and whoever was in them say yes. Here is where the first picture could be sunk: if a question nobody can answer is dropped, and not come back to, the holes come from somewhere else.

## To run it again

```sh
pip install numpy matplotlib && export TALK_DIR=$PWD/talk && mkdir -p $TALK_DIR/labels
curl -s -o gap.zip https://zissou.infosci.cornell.edu/convokit/datasets/gap-corpus/gap-corpus.zip && unzip -q gap.zip -d $TALK_DIR
cd 2026-12-27-questions-and-holes && python talk.py ask $TALK_DIR/labels    # the questions, as the readers saw them
python talk.py report reader1.json reader2.json                            # each {"1": "Y", ...}, letters A Y F W N
python talk_figure.py reader1.json reader2.json who-has-the-answer.png
python worth_figure.py we-go-round-the-question.png

pip install torch transformers scipy nltk scikit-learn                     # the classroom
git clone --depth 1 https://github.com/ddemszky/conversational-uptake && CSV=$PWD/conversational-uptake/data/uptake_data.csv
hf download HuggingFaceTB/SmolLM3-3B --revision fcdab600285a1a9288ed2b08a38e2499bb9cca79 --local-dir model
python classroom.py score $CSV model && python classroom.py ask $CSV $TALK_DIR/labels
python classroom.py report $CSV class1.json class2.json && python listening_figure.py $CSV when-a-teacher-has-listened.png
python classroom_figure.py $CSV class1.json class2.json when-a-teacher-asks.png

git clone --depth 1 https://github.com/uccollab/annomi && MI=$PWD/annomi/AnnoMI-full.csv                    # the counselling
python counsel.py check $MI model && python counsel.py read $MI model && python counsel.py ask $MI $TALK_DIR/labels
python counsel.py report $MI counsel1.json counsel2.json && python mix_figure.py $MI who-has-the-answer-when-somebody-asks.png
```

`readers.json`, `classroom-readers.json` and `counsel-readers.json` keep what the readers here said, by meeting and remark, by exchange, or by talk and turn, with none of the words that were spoken.
