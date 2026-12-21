import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const {WebR} = await import(process.env.WEBR_MODULE ? pathToFileURL(process.env.WEBR_MODULE).href : 'webr');
const activities=JSON.parse(await fs.readFile('clase-7-9-taller/actividades.json'));
const r=new WebR();
await r.init();
try {
 await r.evalRVoid('pdf("/tmp/taller.pdf")');
 await r.FS.writeFile('/tmp/wage1.csv', await fs.readFile('clase-1-taller/datos/wage1.csv'));
 const output=[];
 for(const a of activities) {
  // La copia del repositorio permite verificar sin instalar paquetes.
  const code = a[3].split('\n').filter(line => !line.startsWith('install.packages('))
    .join('\n').replace('wooldridge::wage1', 'read.csv("/tmp/wage1.csv")');
  output.push(await r.evalRString('paste(capture.output({'+code+'\n}), collapse="\\n")'));
  await r.evalRVoid(a[5]);
 }
 await r.evalRVoid('stopifnot(nrow(datos)==526, q==2, isTRUE(all.equal(F_scr, anova(restringido, completo)$F[2])), isTRUE(all.equal(F_scr,F_r2)), p_F < .01, abs(cov(x,y_nula)/var(x)) < 1e-10, all(is.finite(as.matrix(tasas)))); dev.off()');
 const numeric=await (await r.evalR('c(t_a,t_b,F_scr,p_a,p_b,p_F,unlist(lapply(c(.01,.05,.1),function(a)c(qt(1-a/2,gl),qf(1-a,q,gl)))),qt(1-p_ejemplo/2,gl))')).toArray();
 const consistency = await (await r.evalR('c(referencia, as.vector(t(as.matrix(tabla_consistencia))))')).toArray();
 const tails = await (await r.evalR('c(gl, qt(.95, gl), qt(.975, gl))')).toArray();
 await fs.writeFile('clase-7-9-taller/resultados.json',JSON.stringify({output,numeric,consistency,tails},null,2)+'\n');
} finally {await r.close()}
