import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const {WebR} = await import(process.env.WEBR_MODULE ? pathToFileURL(process.env.WEBR_MODULE).href : 'webr');
const activities=JSON.parse(await fs.readFile('clase-7-9-taller/actividades.json'));
const r=new WebR();
await r.init();
try {
 await r.installPackages(['wooldridge']);
 await r.evalRVoid('pdf("/tmp/taller.pdf")');
 const output=[];
 for(const a of activities) {
  output.push(await r.evalRString('paste(capture.output({'+a[3]+'\n}), collapse="\\n")'));
  await r.evalRVoid(a[5]);
 }
 await r.evalRVoid('stopifnot(nrow(datos)==526, q==2, isTRUE(all.equal(F_scr, anova(restringido, completo)$F[2])), isTRUE(all.equal(p_delta, coef(summary(reparam))["exper",4]))); dev.off()');
 const numeric=await (await r.evalR('c(t_educ,t_delta,F_scr,p_bilateral,p_delta,p_F,unlist(lapply(c(.01,.05,.1),function(a)c(qt(1-a/2,gl),qf(1-a,q,gl)))))')).toArray();
 await fs.writeFile('clase-7-9-taller/resultados.json',JSON.stringify({output,numeric},null,2)+'\n');
} finally {await r.close()}
