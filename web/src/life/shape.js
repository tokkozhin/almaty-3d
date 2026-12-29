// Общее для форм: плавная линия по точкам и сборка сетки с атрибутами. Три уровня подробности берутся из одной плотной поверхности вместе с её нормалями,
// поэтому и грубая сетка блестит плавно, без граней.
import * as T from 'three'
// монотонная кубическая линия через точки [x, y]: без волн между ними
export function curve(P){
  const n=P.length,h=[],d=[],m=[];for(let i=0;i<n-1;i++){h.push(P[i+1][0]-P[i][0]);d.push((P[i+1][1]-P[i][1])/h[i])}
  for(let i=0;i<n;i++)m.push(i===0?d[0]:i===n-1?d[n-2]:d[i-1]*d[i]<=0?0:3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i]))
  return x=>{if(x<=P[0][0])return P[0][1];if(x>=P[n-1][0])return P[n-1][1];let i=0;while(x>P[i+1][0])i++;const t=(x-P[i][0])/h[i],u=1-t;return(1+2*t)*u*u*P[i][1]+t*u*u*h[i]*m[i]+t*t*(3-2*t)*P[i+1][1]-t*t*u*h[i]*m[i+1]}
}
export function builder(){
  const P=[],N=[],U=[],K=[],I=[]
  return{
    v(p,n,u,k){P.push(...p);const l=Math.hypot(...n)||1;N.push(n[0]/l*127,n[1]/l*127,n[2]/l*127,0);U.push(...u);K.push(...k);return P.length/3-1},
    tri(a,b,c){I.push(a,b,c)},quad(a,b,c,d){I.push(a,b,c,a,c,d)},
    // решётка точек rows×cols: at(i, j) → [p, n, uv, k]; flip — вывернуть
    sheet(rows,cols,at,flip){const s=P.length/3;for(let i=0;i<rows;i++)for(let j=0;j<cols;j++)this.v(...at(i,j));for(let i=0;i<rows-1;i++)for(let j=0;j<cols-1;j++){const a=s+i*cols+j,b=a+1,c=a+cols+1,d=a+cols;flip?this.quad(a,b,c,d):this.quad(a,d,c,b)}},
    get tris(){return I.length/3},
    done(){
      // обход вершин выправляется по нормалям: лицевая сторона всегда наружу
      for(let i=0;i<I.length;i+=3){const [a,b,c]=[I[i]*3,I[i+1]*3,I[i+2]*3],u=[0,1,2].map(k=>P[b+k]-P[a+k]),v=[0,1,2].map(k=>P[c+k]-P[a+k]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];let s=0;for(let k=0;k<3;k++)s+=n[k]*(N[a/3*4+k]+N[b/3*4+k]+N[c/3*4+k]);if(s<0)[I[i+1],I[i+2]]=[I[i+2],I[i+1]]}
      const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(P),3));g.setAttribute('normal',new T.BufferAttribute(new Int8Array(N.map(Math.round)),4,true));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(U),2));g.setAttribute('aK',new T.BufferAttribute(new Float32Array(K),4));g.setIndex(I);return g}
  }
}
