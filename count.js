/* Counts pages and actions, with no cookies, no names and nothing that you typed. It is off until the ballot box is connected.
   It also stays off if your browser asks not to be tracked. */
import{API}from'./config.js';
const off=!API||navigator.globalPrivacyControl||navigator.doNotTrack==='1'||navigator.webdriver||/^(localhost|127\.)/.test(location.hostname);
const today=new Date().toISOString().slice(0,10);let first=false;try{first=localStorage.getItem('judge-school-day')!==today;if(first&&!off)localStorage.setItem('judge-school-day',today)}catch{}
window.jsCount=n=>{if(off)return;const b={n};if(first&&n[0]==='/'){b.first=true;b.r=document.referrer;first=false}fetch(API+'/hit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b),keepalive:true}).catch(()=>{})};
