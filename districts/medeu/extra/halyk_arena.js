// Клумбы у «Халык Арены»: лента с орнаментом перед входом и круглый сад с жёлто-зелёными завитками. Места и размеры — снимок Esri, цвета — съёмка с дрона (ролик 4K, 0:06 и 1:36).
export const rect=[17,24,3,3]
export default function({solid,gz}){
  const RED=0xa8401f,YELLOW=0xd9a92c,LIME=0x9fa93a,EDGE=0xc9c0ae
  const dot=(x,y,w,l,h,a,c)=>solid('paths',x,y,gz(x,y)+h-.15,w,l,.3,a,c)
  // лента: терракотовое поле 44×8 м с жёлтыми «бараньими рогами»
  const A=-39*Math.PI/180,c=Math.cos(A),s=Math.sin(A),P=(u,v)=>[7890.2+c*u-s*v,9585.3+s*u+c*v]
  for(let u=-21.5;u<22;u++){const w=8*Math.sqrt(1-Math.pow(u/23,4));dot(...P(u,0),1.02,w+.8,.1,A,EDGE);dot(...P(u,0),1.02,w,.16,A,RED)}
  for(let k=-2;k<=2;k++)for(const e of [-1,1])for(const m of [-1,1])for(let t=0;t<=16;t++){
    const q=t/16,b=q*4.6,r=1.9*(1-.62*q),u=k*8.2+m*(2.1-r*Math.cos(b)),v=e*(1.1+r*Math.sin(b)*.9);dot(...P(u,v),.62,.62,.22,A+b,YELLOW)}
  // сад: кольца с отростками на газоне, по пять видимых на снимке
  for(const [x,y,a] of [[7842.4,9387.8,0],[7866.8,9395.3,1.1],[7889.2,9380.4,2.2],[7831.5,9364.1,.6],[7876.6,9363.1,2.8]]){
    for(let k=0;k<22;k++){const t=k*Math.PI/11;dot(x+5*Math.cos(t),y+5*Math.sin(t),1.5,1.6,.34,t,LIME)}
    for(const d of [0,2.1,4.2])for(let k=0;k<10;k++){const q=k/9,t=a+d+q*1.5,r=6+q*4.5;dot(x+r*Math.cos(t),y+r*Math.sin(t),1.5,1.5,.34,t,k%3?LIME:YELLOW)}
    dot(x,y,2.4,2.4,.36,a,YELLOW)}
}
