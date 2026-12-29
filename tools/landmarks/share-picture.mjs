import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas'; import fs from 'node:fs';
const R=new URL('../../public/',import.meta.url).pathname; GlobalFonts.registerFromPath(R+'fonts/fredoka.woff2','Fredoka'); GlobalFonts.registerFromPath(R+'fonts/source-sans-3.woff2','Source');
const c=createCanvas(1200,630),g=c.getContext('2d'),im=await loadImage(R+'img/2x/hero4.webp'); const s=Math.max(1200/im.width,630/im.height); g.drawImage(im,1200-im.width*s,(630-im.height*s)*.35,im.width*s,im.height*s);
const l=g.createLinearGradient(0,0,760,0); l.addColorStop(0,'rgba(20,32,12,.94)'); l.addColorStop(.62,'rgba(20,32,12,.66)'); l.addColorStop(1,'rgba(20,32,12,0)'); g.fillStyle=l; g.fillRect(0,0,1200,630);
g.fillStyle='#ffd45e'; g.beginPath(); g.roundRect(64,72,310,44,22); g.fill(); g.fillStyle='#3b2206'; g.font='600 21px Fredoka'; g.letterSpacing='2px'; g.fillText('14 STOPS WITH WILMA',92,102); g.letterSpacing='1px';
g.shadowColor='rgba(0,0,0,.45)'; g.shadowOffsetY=4; g.shadowBlur=8; g.fillStyle='#fff8e6'; g.font='700 98px Fredoka'; ['THE','CONVERSION','TRAIL'].forEach((t,i)=>g.fillText(t,60,216+i*94)); g.shadowColor='transparent'; g.letterSpacing='0px';
g.fillStyle='#f4e6c2'; g.font='400 29px Source'; g.fillText('Walk a Pennsylvania LLC to a Delaware',64,470); g.fillText('corporation, one trail stop at a time.',64,508); g.fillStyle='#ffd45e'; g.font='600 24px Fredoka'; g.fillText('Free for transactional clinics',64,562);
fs.writeFileSync(R+'share.jpg',c.toBuffer('image/jpeg',84)); console.log(fs.statSync(R+'share.jpg').size);
