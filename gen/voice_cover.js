/* 把所有会被朗读的字符串收集出来，并附上页面自己的哈希（h36），
   交给 gen/voice_cover.py 比对 v\ 里有没有对应 mp3。
   注意：哈希必须由页面算——app 的 h36 按 UTF-16 码元遍历，生僻字（非 BMP）的
   结果和 Python 按码点遍历不一致，用 Python 算会误判缺音频。 */
(function(){
  const out = {word: [], ex: [], gloss: [], rel: []};
  const seen = {};
  function add(bucket, s){
    if(!s) return;
    s = String(s);
    if(!seen[bucket + '\u0000' + s]){ seen[bucket + '\u0000' + s] = 1; out[bucket].push([s, h36(s)]); }
  }
  for(let i = 0; i < WORDS.length; i++){
    const w = WORDS[i];
    if(w.r) add('word', w.r);
    const raw = EXBANK[w.k] || [[w.ex, w.cn]];
    const n = Math.min(EXLIMIT[w.k] || raw.length, raw.length);
    for(let j = 0; j < n; j++){
      if(raw[j] && raw[j][0]) add('ex', raw[j][0]);
    }
  }
  Object.keys(GLOSS).forEach(function(k){
    const g = GLOSS[k];
    add('gloss', (g && g.k) ? g.k : k);
  });
  Object.keys(RELKANA).forEach(function(k){
    add('rel', k);
    add('rel', RELKANA[k]);
  });
  return JSON.stringify(out);
})()
