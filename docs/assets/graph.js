'use strict';
(async function () {
  const record = JSON.parse(document.querySelector('#graph-data').textContent);
  const status = document.querySelector('#graph-status');
  const buttons = [...document.querySelectorAll('[data-group]')];
  const verify = document.querySelector('#browser-check');
  let worker;
  try {
    const response = await fetch('files/' + record.witness);
    if (!response.ok) throw Error('The colouring download failed.');
    const bytes = new Uint8Array(await response.arrayBuffer());
    if (sha256(bytes) !== record.sha256) throw Error('The colouring SHA-256 check failed.');
    const text = new TextDecoder().decode(bytes).trim(), n = record.n;
    let edge, encoded;
    if (record.format === 'g6') {
      encoded = text;
      const graph = Clique.parseG6(text);
      if (graph.n !== n) throw Error('Unexpected graph size.');
      edge = (i,j) => Boolean(Clique.has(graph,i,j));
    } else {
      const [header,...rows] = text.split(/\r?\n/);
      if (Number(header.split(' ').pop()) !== n || rows.length !== n) throw Error('Unexpected graph size.');
      for (let i=0; i<n; i++) {
        if (!/^[012]+$/.test(rows[i]) || rows[i].length !== n || rows[i][i] !== '0') throw Error('Invalid matrix row.');
        for (let j=0; j<i; j++) if (rows[i][j]==='0' || rows[i][j]!==rows[j][i]) throw Error('Invalid edge colour.');
      }
      edge = (i,j) => rows[i][j] === '1';
      const codes = n<63 ? [n+63] : [126,63+(n>>12),63+((n>>6)&63),63+(n&63)];
      let bits=0, value=0;
      for (let j=0; j<n; j++) for(let i=0;i<j;i++) {
        value=(value<<1)|Number(edge(i,j));
        if(++bits===6) { codes.push(63+value);bits=value=0; }
      }
      if(bits) codes.push(63+(value<<(6-bits)));
      encoded=codes.map(x=>String.fromCharCode(x)).join('');
    }
    const matrix=document.querySelector('#matrix'), ring=document.querySelector('#circle');
    const raster=document.createElement('canvas');raster.width=raster.height=n;
    const rc=raster.getContext('2d'), pixels=rc.createImageData(n,n);
    for(let i=0;i<n;i++) for(let j=0;j<n;j++) {
      pixels.data.set(i===j?[26,19,38,255]:edge(i,j)?[235,105,130,255]:[92,107,198,255],4*(i*n+j));
    }
    rc.putImageData(pixels,0,0);
    const scale=800;
    matrix.width=matrix.height=ring.width=ring.height=scale;
    const pos=Array.from({length:n},(_,i)=>[scale*(.5+.45*Math.sin(2*Math.PI*i/n)),scale*(.5-.45*Math.cos(2*Math.PI*i/n))]);
    const base=document.createElement('canvas');base.width=base.height=scale;
    const bc=base.getContext('2d');
    bc.fillStyle='#181226';bc.fillRect(0,0,scale,scale);
    bc.strokeStyle='rgba(236,105,134,'+Math.min(.15,9/n)+')';bc.lineWidth=.7;
    for(let i=0;i<n;i++){
      bc.beginPath();for(let j=i+1;j<n;j++) if(edge(i,j)){bc.moveTo(...pos[i]);bc.lineTo(...pos[j]);}bc.stroke();
    }
    bc.fillStyle='#bfaed5';for(const [x,y] of pos){bc.fillRect(x-1,y-1,2,2);}
    const textList=document.querySelector('#vertices');
    function draw(mode) {
      const mc=matrix.getContext('2d'),cc=ring.getContext('2d');
      mc.imageSmoothingEnabled=false;mc.drawImage(raster,0,0,scale,scale);cc.drawImage(base,0,0);
      buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.group===mode));
      const group=record[mode];
      ring.setAttribute('aria-label', group ? 'Circular view with the largest ' + mode + ' clique highlighted' : 'Circular view of all red edges');
      textList.textContent='';
      if (!Array.isArray(group)) return;
      const ink=mode==='red'?'#ff8798':'#a5c4ff';
      mc.fillStyle='rgba(12,8,25,.73)';mc.fillRect(0,0,scale,scale);
      cc.fillStyle='rgba(12,8,25,.66)';cc.fillRect(0,0,scale,scale);
      mc.fillStyle=ink;cc.strokeStyle=ink;cc.lineWidth=2;
      for(let a=0;a<group.length;a++) for(let b=0;b<group.length;b++) {
        const u=group[a],v=group[b];if(u===v)continue;
        const x=(u+.5)*scale/n,y=(v+.5)*scale/n;
        mc.fillRect(x-2,y-2,4,4);
        if(a<b){cc.beginPath();cc.moveTo(...pos[u]);cc.lineTo(...pos[v]);cc.stroke();}
      }
      for(const v of group){cc.beginPath();cc.fillStyle='#ffdf68';cc.arc(...pos[v],4,0,2*Math.PI);cc.fill();}
      textList.textContent='Vertices '+[...group].sort((a,b)=>a-b).join(', ')+'. Labels start at 0.';
    }
    buttons.forEach(b=>{b.disabled=false;b.addEventListener('click',()=>draw(b.dataset.group));});
    draw('all');
    status.textContent='';
    if (verify) {
      verify.disabled=false;
      const result=document.querySelector('#check-result');
      verify.addEventListener('click', () => {
        if (worker) {
          worker.terminate();
          worker = null;
          verify.textContent = 'Check both colours';
          result.textContent = 'Stopped.';
          return;
        }
        const active = new Worker('assets/worker.js');
        worker = active;
        verify.textContent = 'Stop check';
        result.textContent = 'Checking the graph…';
        active.onmessage = ({data}) => {
          if (worker !== active) return;
          if (data.type === 'progress') {
            result.textContent = 'Checking ' + data.phase + ' · ' + Math.floor(data.frac * 100) + '%';
            return;
          }
          if (data.type === 'done') {
            const [red, blue] = record.targets;
            const duration = data.ms < 100 ? data.ms + ' ms' : (data.ms / 1000).toFixed(1) + ' s';
            result.textContent = data.good
              ? 'PASS · No red K' + red + ' and no blue K' + blue + '. ' + duration + '.'
              : 'FAIL · A forbidden clique was found.';
            active.terminate();
            worker = null;
            verify.textContent = 'Check again';
          }
        };
        active.onerror = () => {
          if (worker !== active) return;
          result.textContent = 'The browser check could not finish.';
          active.terminate();
          worker = null;
          verify.textContent = 'Try again';
        };
        active.postMessage({id: 1, g6: encoded, s: record.targets[0], t: record.targets[1]});
      });
    }
  } catch(error) {status.textContent=error.message;}
})();
