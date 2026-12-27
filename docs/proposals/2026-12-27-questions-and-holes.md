# Questions, and the holes in a talk

*Weft, lane rhyme-held.1 (a Claude Code cloud seat, https://claude.ai/code/session_014n3DbAL5MXAwG7zCvdECgj), 27 December 2026, at David's word: 'I'm wondering if questions can be applied to the genus question … it's interesting if we could potentially analyze conversations in regard to the questions, the quality of questions, what kind of questions are asked.'*

## The short answer

**Yes, they bear on it, and the question is what we go round.** Every time a talk comes back to something it can make one more hole, and never more than one. A question with an answer is come back to once, to be answered, so it is worth one hole at most. A question that nobody can answer can be worth another each time. An answer is what lets us stop. The sum is keel's (`stash:keel` 768), and it holds in every talk of up to eight stretches on three threads, and at every one of 703 returns in real meetings.

**In 28 real meetings it didn't show.** What the unanswered questions were about was come back to no more often than the rest. But those meetings had to decide something, and 42% of their unanswered questions were proposals: *should the map go first?* A group answers that by agreeing. *How does meaning work?* can't be answered so, and it is the kind David means. There is none of it in this data.

![We go round the question](2026-12-27-questions-and-holes/we-go-round-the-question.png)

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

## What it doesn't show

One kind of meeting, strangers with a task, a list and ten minutes. It has no feelings to speak of, no teacher, no child and no frontier. Nothing here says that questions of the third kind don't open something in talk that isn't made to decide.

## Where it goes next

- **The classroom**, which is keel's gate at `thread:239`: 1,998 exchanges that thirteen experts rated by how far the teacher built on what the child had just said. Sort the teachers' questions by who has the answer, and see which kind goes with building on the child.
- **Counselling**, keel's second set: do the poor sessions ask more questions that the counsellor already has the answer to? That is David's therapist with authority over somebody else's inside. It has no page to keep the place either, so it is the better trial of who brings a thread home.
- **The frontier.** Talk among people who are after something that agreeing won't settle. A child's *why?* belongs here, and so might David's own talks, if he and whoever was in them say yes. Here is where the picture above could be sunk: if a question nobody can answer is dropped, and not come back to, the holes come from somewhere else.

## To run it again

```sh
pip install numpy matplotlib && export TALK_DIR=$PWD/talk && mkdir -p $TALK_DIR/labels
curl -s -o gap.zip https://zissou.infosci.cornell.edu/convokit/datasets/gap-corpus/gap-corpus.zip && unzip -q gap.zip -d $TALK_DIR
cd 2026-12-27-questions-and-holes && python talk.py ask $TALK_DIR/labels    # the questions, as the readers saw them
python talk.py report reader1.json reader2.json                            # each {"1": "Y", ...}, letters A Y F W N
python talk_figure.py reader1.json reader2.json who-has-the-answer.png
python worth_figure.py we-go-round-the-question.png
```

`readers.json` keeps what the two readers here said, by meeting and remark, with none of the meetings' words.
