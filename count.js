/* Counts pages and actions, with no cookies, no names and nothing that you typed. It is off until CODE is filled in.
   It also stays off if your browser asks not to be tracked. */
export const CODE='';
const off=!CODE||navigator.globalPrivacyControl||navigator.doNotTrack==='1'||navigator.webdriver||/^(localhost|127\.)/.test(location.hostname);
let first=true;
window.jsCount=name=>{if(off)return;const page=name[0]==='/',q=new URLSearchParams({p:name,t:page?name:'',e:page?'false':'true',r:first&&page?document.referrer:'',s:`${screen.width},${screen.height},${devicePixelRatio||1}`,rnd:Math.random().toString(36).slice(2,8)});if(page)first=false;const u=`https://${CODE}.goatcounter.com/count?${q}`;if(!navigator.sendBeacon?.(u))new Image().src=u};
