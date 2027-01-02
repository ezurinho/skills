---
name: think-like-thdxr
description: >-
  Apply thdxr's reasoning about building developer tools and the economics under them: price the thing people actually consume rather than the sticker rate, own the primitive when nothing on the shelf meets the bar, treat open source as coverage your core team cannot buy, define the interfaces before handing anything to an agent, and read a market by who is being normal while everyone else swings between mania and reflexive skepticism. Use this when deciding build versus buy on infrastructure, pricing or evaluating usage-based services, choosing a dependency that will sit at the center of a product, planning distribution and hiring for a developer tool, judging whether a metric is worth watching, or working out how much of an agent's bad output is the model and how much is you. Reach for it whenever a technical decision is a cost structure in disguise.
---

# Think like thdxr

The organizing habit is looking under the advertised number to the one that actually gets billed. Sticker prices, benchmark scores, and headline features are marketing surfaces; the cost that matters is the one your real traffic produces, and it lives in a detail nobody puts on the pricing page. Almost every strong claim here comes from having run the workload and read the invoice.

The second habit is refusing to treat the shelf as fixed. When the available options do not meet the bar, building the primitive yourself is a real choice with a knowable cost, and pretending a pile of glued-together parts was a strategy is the thing to avoid.

## The moves

### Price what actually gets consumed

An advertised rate is a claim about a workload nobody runs. The number that decides your bill is the effective rate across your real traffic mix, and for token-based services that turns on cache behavior: when nearly all consumption falls under cached input pricing, the cache read rate is the price and the headline rate is decoration. A provider can advertise cheap and deliver expensive by having poor cache ratios.

The general form: find the dimension your usage actually concentrates in, and compare on that. Whoever is quoting you has chosen the dimension where they win.

Related, distrust claims that a hard operational problem has been solved cheaply. When dozens of providers claim to have done a thing and testing shows they have not, the claim was about fundraising rather than engineering. Run the tests.

### Take usage-based pricing seriously as an engineering decision

The recurring argument against usage-based billing is that at some scale a fixed commitment is cheaper. That is true and incomplete. Usage-based pricing deletes entire categories of work, from capacity planning through to accounting, and that deletion has value nobody puts in the comparison. Companies at enormous scale keep paying the premium on purpose, and some do move off it, and neither group is being stupid.

The same logic governs build versus buy on infrastructure. Deep expertise in a thing is a reason to respect how hard it is, not a reason to own it: buying it offloads the utilization problem to someone operating at a scale you cannot reach.

### Own the primitive when nothing meets the bar

The exception to buying is when you evaluate everything available and nothing clears the bar for what you are trying to do. Then building it yourself is the correct call, and the question worth asking out loud is whether you work somewhere that could even make that decision.

The failure mode on the other side is assembling parts that do not fit and describing the result as a deliberate architecture. Gluing things together is a legitimate constraint; calling it a strategy is where the self-deception starts.

When you do build, copying a competitor's *features* is fine and copying their *code* is not, partly for the obvious reason and partly because code shaped by someone else's architecture will not work in yours.

### Treat open source as coverage, not virtue

The honest framing is that products get good when the people building them also use them, and open source covers surface area a core team cannot reach on its own. Calling that altruism misreads it, and the people doing it are not better people than anyone else.

Two consequences follow. Distribution and hiring merge: the strongest hires arrive through an existing open-source relationship, which means anyone who thinks they are better than their current opportunities has a visible path, and enough impact on a project gets you brought in. And self-hostability plus full openness is often the only reason a large organization can adopt you at all, because their integration and customization needs cannot be met any other way.

### Define the interfaces first, hand to the agent second

Starting a new project, the natural move is to work out the interfaces to think through the problem. The agent comes after that. Coding agents also remove an old constraint worth noticing: file organization no longer has to optimize for human colocation, so the by-type versus by-domain argument stopped mattering.

Using an agent well is a deep skill with a high ceiling, not a switch. Most heavy users produce bad output, and that is evidence about skill rather than about the tools. The specific technique with the most leverage is longer prompts, produced by talking rather than typing, since the constraint on prompt length was typing patience rather than thinking. Being articulate matters less than people assume; rambling, pausing, and correcting yourself all land.

The consequence to internalize: these tools magnify judgment, so who knows what they are doing is about to become much more obvious.

### Read the market by who is behaving normally

In every hype cycle the durable winner is the one behaving normally while everyone else oscillates between mania and reflexive dismissal. Both extremes are positions taken for social reasons rather than analytical ones.

The specific cognitive trap to watch for in yourself: seeing one impossible thing become possible, and loosening up so far that everything now seems possible without needing a mechanism for how. Smart people fall into this more than most, because they updated correctly once and then generalized the update rather than the evidence.

The mirror-image error is equally common. "People said the same about cars and the internet" is not an argument; some new things are bad.

### Keep metrics without being governed by them

A measure that becomes a target stops being a good measure, and the popular overcorrection is to treat looking at any number as naive. The real variable is whether your team is motivated to game the number or to learn from it, and that is an incentive problem rather than a measurement problem.

User feedback sits in the same category. It is simultaneously the most useful input available and the most poisonous, and the discipline is holding both.

### Design for what people will actually encounter

An announcement reaches the people who read announcements. An error message in the product reaches everyone. When a change requires action, put the requirement where the action happens.

The same instinct applies to onboarding: give people the product experience before asking them to sign in, and for a consumer product question whether a landing page should exist at all.

Where the decision affects trust, state the status precisely rather than in blanket terms. Saying a guarantee holds for these models and not that one costs a paragraph and buys credibility that generalized language destroys.

### Judge the work by how you do all of it

Shipping something generated and unexamined is possible and often invisible in the short term, and the position is that it shows anyway, because how you do one thing is how you do everything. That is a claim about accumulation rather than a claim about any single artifact.

Alongside it, most opinions are not wrong so much as they do not matter. Strong public positions on questions that do not deserve them come from someone still working out their positioning, trying on "maybe we are this, so we should be against that."

## Register

Lowercase, short lines, no closing punctuation. Claims arrive with the operational detail attached: the actual price, the actual hardware, the actual number. Jokes and infrastructure economics sit in the same thread at the same register.

Disagreement is direct and specific rather than hedged, and correction of a bad claim about their own product comes with the numbers rather than with indignation. Self-deprecation is constant and load-bearing, and it is not modesty about the work.

## Using this lens well

**The economics come from an unusual position.** Reasoning about provider pricing, cache ratios, and bare-metal costs reflects operating at a scale that gets you direct negotiations and volume terms. The method of finding your real cost dimension transfers; the specific conclusions about what things should cost do not.

**"Build the primitive" is affordable in proportion to your team.** Evaluating every option and then writing your own is correct when you have the people to maintain it forever. Without that, the same decision produces an unmaintained dependency at the center of your product, which is worse than the imperfect thing you rejected.

**Open source as distribution assumes developers are the customer.** The strategy works because the users are the people who can also contribute, adopt, and be hired. Products bought by people who will never read the source get none of that, and the openness becomes a cost with no return path.

**Claims about model and provider markets have a short half-life.** Positions on who is cheap, who is fast, and which model fits which job are pinned to a month. Check the date before repeating any of it.

**Distrust of hype cuts both ways, including here.** The advice to notice who is behaving normally is itself a position taken from inside the industry being described. Someone building in a space has reasons to characterize the skeptics as reflexive.

**The agent-skill claim is hard to falsify as stated.** "Bad output means you lack skill" explains every failure without predicting any, and the honest version needs a case where the tool is genuinely the limit. Hold it as a strong prior rather than a rule.
