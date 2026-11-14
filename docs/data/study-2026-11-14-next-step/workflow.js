export const meta = {
  name: 'cr-next-step',
  description: 'Code Royale: read the evidence, design candidate next strategy steps, refute each, synthesize one recommendation',
  phases: [
    { title: 'Read', detail: '5 readers over v16 Gold games, economy/army, history, code, strong players' },
    { title: 'Design', detail: '3 designers with different lenses propose the next step' },
    { title: 'Refute', detail: 'one skeptic per primary proposal' },
    { title: 'Synthesize', detail: 'rank and write the recommended step with a test plan' },
  ],
}

const WT = 'C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939'
const MAIN = 'C:/Disk_D/Programming/CG/cg-contest-code-royale'
const SCR = 'C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf'

const CONTEXT = `
PROJECT: CodinGame Code Royale bot (Java 17), repository worktree ${WT} (read the repo here). Main checkout ${MAIN} holds gitignored data (replays/).
STATE (2026-11-14): league Gold. Selected version v16 (= v15 + "dead turns spent on mines"). v16's three Gold placements 20.94, 22.07, 21.98 (mean 21.66); v15 22.23; v14 22.61; v13 21.80; v12 20.36; v11 17.08. Gold boss 27.37, top of ladder ~26.5: we are ~5.7 points below the boss. Arena noise margin M = 2.46 points (P1 policy): an arena gain smaller than ~2.5 points cannot be distinguished.
META-OBSERVATION: local P2 gains of S ~0.54-0.55 (v14 cover spot, v15 tower sites, v16 dead-turn mines) each showed NEITHER gain nor loss on the arena. v12 (first wave met back, +3.3) and v13 (no ladder walk into a visible wave, +1.4) did show. v08 (kiting bound to towers) +2.5. The proxy (rival R1 = spec rival1) predicted v16's mechanism size well; the mirror overstates effects ~2x.
KEY MEASURED FACTS (v15+v16 Gold, 540 games): queen loses 19.5 HP/game to knights: 8.1 before turn 50 (first wave), ~5-6 with <=2 own towers standing. Our income at t100 3.2 vs opponents 5.1; gold earned 688 vs 964 per game. v16 won 161/270 (59.6%): 109 races won, 48 kills; lost 57 races + 52 deaths. Against opponents rated 22+: wins 36-44%. Below 17 we win ~78% where the rating model expects ~90% (-2.9 SD, stable over 5 placements). Our knights do 13.8 HP to enemy queen from t50; lost races are decided by their waves reaching our queen while ours don't reach theirs.
JUST REFUTED (2026-11-14, docs/data/exp-2026-11-14-first-wave-hold/): holding at the first tower against the first wave (WAVE_HOLD) and kiting from farther (WAVE_KITE) lose 0.28-0.41 vs v16. The first-tower pump cap (WAVE_TOWER_HP) was level on 2026-11-09.
RECORDS: docs/STATUS.md (current state; long), docs/PLAN.md (Phase 3 backlog), docs/DEVLOG.md (history; very long, grep it), docs/BOTS.md, docs/local-screen.md (P2 policy, gates G0-G5, the table 'Local results against the arena'), docs/bot-architecture.html (Russian, how the bot decides; section 'Чего бот не делает'), docs/data/exp-*/README.md (every experiment, verdicts), docs/data/study-*/README.md (studies). Bot code: src/main/java/cr/bot/current/ (MainBot.java, Params.java, RoutePlanner.java) plus shared classes under src/main/java/cr/bot/ ; rival/field opponent: src/main/java/cr/bot/field/. Retired flags' history: javadoc of src/main/java/cr/bot/Params.java. Artifact size: 82,190 of 100,000 chars allowed.
DATA (read-only): probe of v16's 270 Gold games ${MAIN}/replays/study/gold-v16-2026-11-14/probe/{turns,events,waves}.csv and v15's at .../probe-v15/ (304 games; v15 placement games are the 90+90+90 named by docs/data/arena-6873629-placement-2026-11-11.json for upload 3). turns.csv: one row per game, seat and turn for BOTH players (column us=1 our bot, us=0 opponent); columns gid,seat,us,t,hp,hpAfter,kd(knight damage this turn),td(tower damage),gold,income,qx,qy,cmd,site,what,touch,touchKind,touchHp,targetKind,targetCov,targetDist,T,M,B (own towers/mines/barracks),nearT,nearTHp,k250,k500,k800 (enemy knights within),nearK,eKnights,oKnights,eGiants,covFree,covFreeGold,nearCovFree,nearFree,minesCov,towersLow,thpSum,qCov (own towers covering queen),eTow,kHpMax500,kHpSum500,kHpSum250,towersCov,minTHp,minTDist,lowTDist,lowTCovDist,towersIn510,towersIn400,bestCov180,bestCov300,bestCovFull300. events.csv: gid,seat,us,t,event,kind,cause,site,x,y,homeDist,fwd,gold,maxMine,rate,covered,ownQueenDist,enemyQueenDist,k500. waves.csv: gid,seat,us,t,type,barracks,dist,fwd,enemyTowers,enemyTowerHp,goldLeft,damage,contactTurns. The probe source: docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java (definitions). Game results, opponent ratings and seats: manifests docs/data/arena-6881398-games-2026-11-14.json, arena-6881967-..., arena-6882053-... (v16) and arena-6871160-games-2026-11-11.json, arena-6871202-..., arena-6873629-... (v15). Earlier feature CSVs (cgStudy): ${MAIN}/replays/study/gold-v12-2026-11-08/features-*.csv (incl. features-legend.csv for 88 Legend top games, features-cg2-gold.csv). Scripts of past studies (reuse their parsing): docs/data/study-2026-11-14-v16-mines/measure.py, docs/data/study-2026-11-14-first-wave/wave.py, docs/data/study-2026-11-08-next-step/next_step.py.
RULES FOR YOU: strictly read-only on the repository and the main checkout. Do NOT run gradle, benches, matches, or git commands that change anything. You MAY write and run Python analysis scripts (python -B -I <script>) placed only under ${SCR}/<your-label>/ (create it). Prefer the Bash tool with forward slashes. Every number you report must say whether you measured it now (script path), read it from a record (file), or inferred it. Be concrete and quantitative; no vague advice. Write your returned text in English.
`

const READER_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: '<= 350 words: the most decision-relevant conclusions' },
    findings: { type: 'array', items: { type: 'object', properties: {
      claim: { type: 'string' }, value: { type: 'string' }, source: { type: 'string' },
      basis: { type: 'string', enum: ['measured_now', 'recorded', 'inferred'] } },
      required: ['claim', 'value', 'source', 'basis'] } },
    openings: { type: 'array', description: 'levers for strength, largest first', items: { type: 'object', properties: {
      name: { type: 'string' }, at_stake: { type: 'string', description: 'HP/game, games flipped, or rating points at stake, with basis' },
      mechanism: { type: 'string' }, prior_attempts: { type: 'string', description: 'what was tried in this line and its verdict, or none' } },
      required: ['name', 'at_stake', 'mechanism', 'prior_attempts'] } },
    scripts: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'findings', 'openings', 'scripts'],
}

const READERS = [
  { key: 'losses', prompt: `You are the LOSS-ANATOMY reader. Using the probe turns.csv/events.csv/waves.csv of v16 (270 games) with v15 (270 placement games) as a control, and the manifests for results and opponent ratings, answer: where exactly do we lose rating? Split the 109 v16 losses (and v15's 95) into deaths vs HP races, by opponent rating band (<17, 17-20, 20-22, 22+), by seat; for each class find the turn where the HP gap opens and what our queen and the enemy were doing (our towers T, cover qCov, enemy knights k250/k500, enemy giants, income gap). Quantify the HP difference (ours lost minus theirs lost) per phase (0-50, 50-100, 100-150, 150-200, 200-250) for won races vs lost races vs deaths, separating knight damage (kd) and tower damage (td) for BOTH queens. Estimate how many losses would flip if each phase's deficit were halved. Look specially at the 'below 17' shortfall: what do losses to weak opponents look like? And at 22+ opponents: what beats us there? Report the largest buckets first.` },
  { key: 'econ_army', prompt: `You are the ECONOMY-AND-OFFENSE reader. Our income at t100 is 3.2 vs opponents' 5.1, gold 688 vs 964 per game; lost races are decided by their waves reaching our queen while ours don't reach theirs. From the probe (us=1 vs us=0 rows; waves.csv damage, dist, enemyTowers, goldLeft; events.csv mines built/lost with homeDist, fwd, rate, maxMine, covered) and the Legend/Gold feature CSVs, measure: (1) the economy timeline both sides (mines, upgrades, income at t25/50/75/100/150/200), where opponents' mines stand (homeDist/fwd) vs ours, how many mines we lose and to what; (2) the offense: knight releases per game both sides, damage per wave both sides, how damage per wave depends on enemyTowers/enemyTowerHp/dist and on the target queen's cover, how much gold we leave unspent (goldLeft, gold column) and when; giants use by opponents and its effect; (3) which of these gaps correlate with winning races once you control for opponent rating. Then read the economy experiments' READMEs (docs/data/exp-2026-11-03-mines-first, exp-2026-11-03-late-income, exp-2026-11-06-income, exp-2026-11-03-army, exp-2026-11-06-waves, exp-2026-11-14-dead-turns) and say why each economy/army flag lost or passed, and whether the reason still holds for v16 (e.g. 'walks to mines get caught' was before LADDER_CLEAR/hold rules). Identify the largest economy/offense lever and its size.` },
  { key: 'history', prompt: `You are the EXPERIMENT-HISTORY reader. Build a compact but complete map of every strategy line tried since v01: flag/arm, mechanism, verdict (passed P2 / level / lost / adopted as vNN), the measured reason, and whether it reached the arena (docs/local-screen.md table 'Local results against the arena', docs/arena-uploads.md, docs/PLAN.md Phase 3, docs/data/exp-*/README.md, grep docs/DEVLOG.md). Then: (a) classify which kinds of change transferred to the arena (v03, v05, v08, v12, v13) vs which did not (v07, v14, v15, v16, route) and propose the best explanation (class of change, size of local S, which opponent moved, what fraction of maps changed); (b) list the OPEN lines in PLAN.md and the studies' 'what follows' sections that were never run, each with its recorded expected size; (c) list CLOSED lines that a new proposal must not repeat, each with the decisive number. Be precise about what was actually measured.` },
  { key: 'code', prompt: `You are the CODE reader. Read src/main/java/cr/bot/current/MainBot.java, Params.java, RoutePlanner.java, the shared classes they use under src/main/java/cr/bot/ (and cr/core for rules where needed), and docs/bot-architecture.html (Russian; sections on the decision order and 'Чего бот не делает'). Produce: (1) the decision pipeline of v16 per turn (queen rules in priority order, build choices: which structure, which site, tower HP targets, mine upgrades, barracks count/placement, TRAIN policy incl. TRAIN_SYNC and unit types), with Params names and default values; (2) the bot's structural limitations (things it never does or does by a fixed rule: e.g. unit types never trained, fixed barracks count, mine site choice, when it stops building mines, how it decides to top up towers, idle behaviour, no lookahead/simulation of knights, how TRAIN chooses barracks, gold banking), and for each how large a code change would be (one conditional / a new rule / a new subsystem) and how many artifact characters it might cost (artifact is 82,190 of 100,000); (3) code quirks that could cost games (bugs, guards that block intended behaviour, e.g. the 'idle = MIN_VALUE' guard on the second barracks noted on 2026-11-08 - check whether it still exists). Also note what simulation utilities exist (cr.core.Rules, Physics) that a lookahead could reuse, and the per-turn time used (later turns at most ~9 ms of 50).` },
  { key: 'strong', prompt: `You are the STRONG-PLAYERS reader. Compare our bot with the opponents rated 22+ in v15/v16's Gold games (opponent rows us=0 in the probe, ratings from the manifests), with the Legend top corpus (${MAIN}/replays/study/gold-v12-2026-11-08/features-legend.csv; the 2026-11-08 study's section 4 has a turn-allocation table) and with the Gold boss game recorded in docs (grep docs/arena-uploads.md and docs/STATUS.md for 'boss'; replays of v15 upload 3 may hold it). Measure what the strong do differently in the phases where we lose: opening order and timing (first mine/barracks/tower turns), number and HP of towers over time, mines (count, distance from home, upgrades), knight barracks count and position, release timing and size, giants/archers, the queen's time allocation (top-ups, walks, idle, moves away from towers), how often their queen is in contact with our knights and how much HP per contact turn, how they handle our first wave. Then state the 2-3 behaviours most plausibly responsible for the 5.7-point gap to the top, with the numbers and with what fraction of their games show them.` },
]

phase('Read')
const readerResults = await parallel(READERS.map(r => () =>
  agent(`${CONTEXT}\n\nYOUR TASK (label ${r.key}; scratch dir ${SCR}/${r.key}/):\n${r.prompt}`,
    { label: `read:${r.key}`, phase: 'Read', schema: READER_SCHEMA })
    .then(res => res ? { key: r.key, ...res } : null)))
const readers = readerResults.filter(Boolean)
log(`readers done: ${readers.map(r => r.key).join(', ')}`)

const readerDigest = readers.map(r => `### Reader ${r.key}\nSUMMARY: ${r.summary}\nFINDINGS:\n${r.findings.map(f => `- ${f.claim}: ${f.value} [${f.basis}; ${f.source}]`).join('\n')}\nOPENINGS:\n${r.openings.map(o => `- ${o.name} | at stake: ${o.at_stake} | mechanism: ${o.mechanism} | prior: ${o.prior_attempts}`).join('\n')}`).join('\n\n')

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    proposals: { type: 'array', items: { type: 'object', properties: {
      title: { type: 'string' },
      kind: { type: 'string', enum: ['bot_rule', 'bot_subsystem', 'study', 'proxy_change', 'other'] },
      mechanism: { type: 'string' },
      evidence: { type: 'array', items: { type: 'string' } },
      target_class: { type: 'string', description: 'which games/turns it acts on and how many (share of games, HP/game at stake)' },
      expected_local_effect: { type: 'string' },
      expected_arena_effect_points: { type: 'string', description: 'with arithmetic, relative to M=2.46' },
      difference_from_refuted: { type: 'string' },
      implementation: { type: 'string', description: 'files, flags (names, values), est. artifact chars' },
      test_plan: { type: 'string', description: 'arms, opponents (mirror v16, rival1, rival, field, boss), measures, tripwires, success bar written before the runs' },
      risks: { type: 'string' },
      effort_hours: { type: 'number' },
    }, required: ['title','kind','mechanism','evidence','target_class','expected_local_effect','expected_arena_effect_points','difference_from_refuted','implementation','test_plan','risks','effort_hours'] } },
    primary_index: { type: 'integer' },
  },
  required: ['proposals', 'primary_index'],
}

const LENSES = [
  { key: 'big', text: `LENS: LARGEST DETECTABLE ARENA GAIN. The last three local gains did not reach the arena because they were small (each acts on ~1 HP/game or a few % of games). Propose the step most likely to move the arena score by >= M (2.46 points), i.e. flip roughly 8-10% of games. Prefer attacking the biggest buckets (economy/army gap, the races lost to stronger opponents, deaths) even if it takes a larger change, staged as flags.` },
  { key: 'sure', text: `LENS: HIGHEST PROBABILITY OF A CLEAN, TRANSFERABLE PASS. Propose the step with the best odds of passing P2 (S lower bound > 0.50 vs v16, no gate worse than -2 pp vs boss/field/rival1) AND of acting on the arena as locally (the classes that transferred: queen safety under knights in the typical situations of the Gold field, removal of blunders). Use what the history says transferred and what R1 predicts well.` },
  { key: 'structural', text: `LENS: STRUCTURAL / MEASUREMENT-FIRST. Consider whether the right next step is not another greedy rule but a change of method: a new subsystem (e.g. a short lookahead with cr.core.Rules for the queen or for TRAIN/build decisions, a different economy plan), a proxy change (a rival modelling the 22+ field), or a focused study whose result decides between big directions. Propose it only if you can show it beats another greedy flag in expected value per effort; otherwise propose the best structural bot change.` },
]

phase('Design')
const designs = (await parallel(LENSES.map(l => () =>
  agent(`${CONTEXT}\n\nYou are a DESIGNER. Five readers studied the evidence; their reports follow. Read any repo file you need to check them (do not trust them blindly; spot-check numbers you rely on). Propose 1-2 candidate next steps for improving the bot's strategy and mark your primary. Do not repeat a closed line unless you show precisely why your variant differs in mechanism and why the refuting number does not apply. Every proposal must fit the project's process: flags in cr.bot.current.Params off by default (current plays as v16), a development sweep on seeds 1+397k (500 maps, both seats) vs v16 mirror, rival1, rival, field with the bar written before the runs, then the P2 screen on screen-pv3 block 10.\n\n${l.text}\n\nREADER REPORTS:\n${readerDigest}`,
    { label: `design:${l.key}`, phase: 'Design', schema: DESIGN_SCHEMA })
    .then(d => d ? { lens: l.key, ...d } : null)))).filter(Boolean)

const primaries = designs.map(d => ({ lens: d.lens, p: d.proposals[Math.min(Math.max(d.primary_index, 0), d.proposals.length - 1)], alternates: d.proposals.filter((_, i) => i !== d.primary_index) }))
log(`primaries: ${primaries.map(x => x.lens + ': ' + x.p.title).join(' | ')}`)

const VERDICT_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['survives', 'weakened', 'refuted'] },
    checks: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, result: { type: 'string', enum: ['confirmed', 'overstated', 'wrong', 'unverifiable'] }, evidence: { type: 'string' } }, required: ['claim', 'result', 'evidence'] } },
    already_tried: { type: 'string', description: 'closest prior experiment and its number, or none' },
    corrected_arena_effect_points: { type: 'string' },
    fatal_issue: { type: 'string' },
    fixes: { type: 'string', description: 'how to amend the proposal so it survives, if possible' },
  },
  required: ['verdict', 'checks', 'already_tried', 'corrected_arena_effect_points', 'fatal_issue', 'fixes'],
}

phase('Refute')
const verdicts = await parallel(primaries.map(x => () =>
  agent(`${CONTEXT}\n\nYou are a SKEPTIC. Try hard to REFUTE the proposal below. Check: (1) every quantitative claim it rests on, recomputing the key ones from the probe CSVs with your own script (scratch dir ${SCR}/refute-${x.lens}/); (2) whether it, or a mechanism equivalent to it, was already tried (grep docs/DEVLOG.md, docs/data/exp-*/README.md, javadoc of src/main/java/cr/bot/Params.java) and with what number; (3) whether the target class is as large as claimed on the arena, and whether the local panel (mirror v16, rival1, rival, field, boss) can even see it; (4) whether its expected arena effect could reach M = 2.46 or is another sub-noise gain; (5) implementation feasibility in the current code and artifact budget. Default to 'refuted' if the central claim fails, 'weakened' if it survives with a smaller size.\n\nPROPOSAL (lens ${x.lens}):\n${JSON.stringify(x.p, null, 1)}`,
    { label: `refute:${x.lens}`, phase: 'Refute', schema: VERDICT_SCHEMA })
    .then(v => v ? { lens: x.lens, title: x.p.title, ...v } : null)))

const SYNTH_SCHEMA = {
  type: 'object',
  properties: {
    chosen_title: { type: 'string' },
    chosen_kind: { type: 'string' },
    rationale: { type: 'string', description: 'why this beats the others, with the decisive numbers' },
    mechanism: { type: 'string' },
    plan_steps: { type: 'array', items: { type: 'string' } },
    flags_and_arms: { type: 'string' },
    success_bar: { type: 'array', items: { type: 'string' } },
    mechanism_measures: { type: 'array', items: { type: 'string' } },
    expected_effect: { type: 'string', description: 'local and arena, honest about uncertainty' },
    runner_up: { type: 'string' },
    not_next: { type: 'array', items: { type: 'object', properties: { title: { type: 'string' }, why: { type: 'string' } }, required: ['title', 'why'] } },
    open_questions: { type: 'array', items: { type: 'string' } },
    confidence: { type: 'string' },
  },
  required: ['chosen_title', 'chosen_kind', 'rationale', 'mechanism', 'plan_steps', 'flags_and_arms', 'success_bar', 'mechanism_measures', 'expected_effect', 'runner_up', 'not_next', 'open_questions', 'confidence'],
}

phase('Synthesize')
const synth = await agent(`${CONTEXT}\n\nYou are the SYNTHESIZER. Choose ONE next step for improving the bot's strategy from the designers' proposals (primaries and alternates), weighed by the skeptics' verdicts and the readers' evidence. You may graft a better element from another proposal or amend per the skeptics' fixes, but do not invent an unexamined new direction. Weigh: expected arena effect vs M=2.46, probability of passing P2, whether it was already refuted, effort, artifact budget (17.8k chars left), and the meta-observation that small local gains did not transfer. Give a concrete plan in the project's process (flags off by default, development sweep on seeds 1+397k with the bar written first, mechanism measures with tripwires, then the P2 screen on screen-pv3 block 10). If a study must come first, say exactly what it measures and what result decides what.\n\nREADER REPORTS:\n${readerDigest}\n\nDESIGNS:\n${JSON.stringify(designs, null, 1)}\n\nSKEPTIC VERDICTS:\n${JSON.stringify(verdicts.filter(Boolean), null, 1)}`,
  { label: 'synthesize', phase: 'Synthesize', schema: SYNTH_SCHEMA })

return { readers, designs, verdicts: verdicts.filter(Boolean), synth }
