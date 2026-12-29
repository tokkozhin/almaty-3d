// Положение солнца (алгоритм NOAA). Алматы: UTC+5 с 1 марта 2024, раньше UTC+6.
export const LAT=43.2016,LON=76.8920,r=Math.PI/180;
export const tz=(y,m,d)=>Date.UTC(y,m-1,d)>=Date.UTC(2024,2,1)?5:6;
function eph(jc){
  const L0=(280.46646+jc*(36000.76983+jc*.0003032))%360,M=357.52911+jc*(35999.05029-.0001537*jc),e=.016708634-jc*(.000042037+.0000001267*jc);
  const C=Math.sin(M*r)*(1.914602-jc*(.004817+.000014*jc))+Math.sin(2*M*r)*(.019993-.000101*jc)+Math.sin(3*M*r)*.000289;
  const om=125.04-1934.136*jc,lam=L0+C-.00569-.00478*Math.sin(om*r),ob=23+(26+(21.448-jc*(46.815+jc*(.00059-jc*.001813)))/60)/60+.00256*Math.cos(om*r);
  const dec=Math.asin(Math.sin(ob*r)*Math.sin(lam*r)),y=Math.tan(ob*r/2)**2;
  const eq=4/r*(y*Math.sin(2*L0*r)-2*e*Math.sin(M*r)+4*e*y*Math.sin(M*r)*Math.cos(2*L0*r)-.5*y*y*Math.sin(4*L0*r)-1.25*e*e*Math.sin(2*M*r));
  return{dec,eq};}
export function sun(y,m,d,min){ // min — минуты местного времени
  const utc=min-tz(y,m,d)*60,jc=(Date.UTC(y,m-1,d)/864e5+2440587.5+utc/1440-2451545)/36525,{dec,eq}=eph(jc);
  const h=((utc+eq+4*LON)/4-180)*r,la=LAT*r,up=Math.sin(la)*Math.sin(dec)+Math.cos(la)*Math.cos(dec)*Math.cos(h);
  const E=-Math.cos(dec)*Math.sin(h),N=Math.cos(la)*Math.sin(dec)-Math.sin(la)*Math.cos(dec)*Math.cos(h);
  const alt0=Math.asin(up)/r,ref=alt0>85?0:alt0>5?(58.1/Math.tan(alt0*r)-.07/Math.tan(alt0*r)**3)/3600:alt0>-.575?(1735+alt0*(-518.2+alt0*(103.4+alt0*(-12.79+alt0*.711))))/3600:-20.772/Math.tan(alt0*r)/3600;
  return{E,N,up,alt:alt0+ref,az:(Math.atan2(E,N)/r+360)%360};}
export function dayInfo(y,m,d){const f=t=>sun(y,m,d,t).alt+.2667;let rise=null,set=null,noon=0,mx=-99;
  for(let t=0;t<1440;t++){const a=f(t),b=f(t+1);if(a>mx){mx=a;noon=t}if(a<0&&b>=0)rise=t-a/(b-a);if(a>=0&&b<0)set=t+a/(a-b)}return{rise,set,noon,max:mx-.2667};}
