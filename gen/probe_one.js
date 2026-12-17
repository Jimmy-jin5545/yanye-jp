/* 查看单个词实际例句 */
(()=>{
  const k = '砂糖';
  const exs = EXBANK[k] || [];
  return JSON.stringify({ n: exs.length, rows: exs.map(function(e){ return [e[0], e[2] || '无标签']; }) });
})()
