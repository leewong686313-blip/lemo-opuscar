// Règles : '#' mur, ' ' sol, '.' dalle, '$' cube, '*' cube sur dalle, '@' Kubi, 'o' trou, 'E' sortie.
// Un cube poussé dans un trou le comble. Gagné : toutes les dalles couvertes et Kubi sur la sortie.
function parseLevel(rows){
  const h=rows.length,w=Math.max(...rows.map(r=>r.length)),n=w*h,wall=new Uint8Array(n),isPlate=new Uint8Array(n),holeBit=new Int32Array(n),boxes=[],holes=[];
  let p=0,exit=0,nPlates=0;
  for(let r=0;r<h;r++)for(let c=0;c<w;c++){const ch=rows[r][c]||'#',i=r*w+c;
    if(ch=='#')wall[i]=1;if(ch=='.'||ch=='*'){isPlate[i]=1;nPlates++}if(ch=='$'||ch=='*')boxes.push(i);
    if(ch=='@')p=i;if(ch=='E')exit=i;if(ch=='o'){holeBit[i]=1<<holes.length;holes.push(i)}}
  return {w,h,wall,isPlate,holeBit,holes,exit,nPlates,start:{p,boxes,filled:0}};
}
function solve(L,st,cap){
  const {w,wall,isPlate,holeBit,exit,nPlates}=L,D=[-w,1,w,-1],DC='URDL';
  const key=(p,b,f)=>p+'|'+b.join(',')+'|'+f;
  const won=(p,b)=>{if(p!==exit)return false;let c=0;for(const x of b)if(isPlate[x])c++;return c===nPlates};
  const s0=[st.p,st.boxes.slice().sort((a,b)=>a-b),st.filled];
  if(won(s0[0],s0[1]))return '';
  const seen=new Set([key(s0[0],s0[1],s0[2])]),Q=[s0],par=[-1],mv=[''];
  for(let i=0;i<Q.length;i++){
    if(i>cap)return null;
    const p=Q[i][0],b=Q[i][1],f=Q[i][2];
    for(let d=0;d<4;d++){
      const q=p+D[d];if(wall[q])continue;if(holeBit[q]&&!(f&holeBit[q]))continue;
      let nb=b,nf=f;const bi=b.indexOf(q);
      if(bi>=0){const r=q+D[d];if(wall[r]||r===exit||b.indexOf(r)>=0)continue;
        nb=b.slice();if(holeBit[r]&&!(f&holeBit[r])){nb.splice(bi,1);nf=f|holeBit[r]}else{nb[bi]=r;nb.sort((x,y)=>x-y)}}
      const k=key(q,nb,nf);if(seen.has(k))continue;seen.add(k);Q.push([q,nb,nf]);par.push(i);mv.push(DC[d]);
      if(won(q,nb)){let s='',j=Q.length-1;while(j>0){s=mv[j]+s;j=par[j]}return {path:s,filled:nf}}
    }
  }
  return false;
}
