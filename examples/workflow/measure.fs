// measure.fs: ONE run of the demo line, {{HOURS}} hours, seed {{SEED}}. Output: KPI lines (tab separated).
// Works on examples/demo.fsm and on the model from build_model.py (same object names).
// Warm-up: row WARMUP_H of the global table "Assumptions" if the model has it, else 0. The run goes to the end of the
// warm-up, resets the statistics (resetstats), then runs to {{HOURS}}. Every KPI covers the measured part only.
// Used by validate_model.py, experiment.py (as the flexsim-experiment --script) and `fs.py reps`.
double H0 = convert(getmodelunit(START_TIME), FS_DATETIME, MODEL_TIME);
double HOUR = convert(getmodelunit(START_TIME) + 3600, FS_DATETIME, MODEL_TIME) - H0;  // one hour in model time
double WARM_H = 0;
if (objectexists(model().find("Tools/GlobalTables/Assumptions"))) WARM_H = Table("Assumptions")["WARMUP_H"][1];
resetmodel();
for (int s = 0; s <= 99; s++) randinit(s, {{SEED}} * 1000 + s + 1);
if (WARM_H > 0) {
	stoptime(WARM_H * HOUR);
	runfunction(1);
	resetstats();
}
double T_W = time();
stoptime({{HOURS}} * HOUR);
runfunction(1);
double span = time() - T_W;

Object src = Model.find("Source1");
Object que = Model.find("Queue1");
Object pro = Model.find("Processor1");
Object snk = Model.find("Sink1");
double busy = 0;
Table prof = pro.stats.state().profile;
for (int r = 1; r <= prof.numRows; r++) {
	if (prof[r][1] == "processing") busy = prof[r][2];
}
fileopen("{{OUT}}", "w");
fpt("SEED\t" + string.fromNum({{SEED}})); fpr();
fpt("KPI\tmeasured_h\t" + string.fromNum(span / HOUR, 3)); fpr();
fpt("KPI\tthroughput_h\t" + string.fromNum(snk.stats.input.value / span * HOUR, 4)); fpr();
fpt("KPI\tqueue_wait_s\t" + string.fromNum(que.stats.staytime.average / HOUR * 3600, 4)); fpr();
fpt("KPI\tqueue_content_avg\t" + string.fromNum(que.stats.content.average, 4)); fpr();
fpt("KPI\tqueue_content_max\t" + string.fromNum(que.stats.content.maximum, 0)); fpr();
fpt("KPI\tprocessor_busy_pct\t" + string.fromNum(busy / span * 100, 4)); fpr();
fpt("KPI\tarrivals_h\t" + string.fromNum(src.stats.output.value / span * HOUR, 4)); fpr();
fpt("KPI\tqueue_capacity\t" + string.fromNum(getvarnum(que, "maxcontent"), 0)); fpr();
fpt("END t=" + string.fromNum(time(), 1) + " warm=" + string.fromNum(T_W, 1)); fpr();
fileclose();
