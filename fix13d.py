tail = r'''
    private fun lungHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>🫁 Human Lung Simulator</h2>
        <canvas id="c"></canvas>
        <div class="row"><label>Breath Speed</label><input id="sp" type="range" min="10" max="100" value="40"></div>
        <div class="box">Diaphragm down -> Inhale (O2 in Alveoli) | Diaphragm up -> Exhale (CO2 out)</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let t=0;
        function fit(){cv.width=innerWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
        addEventListener('resize',fit);setTimeout(fit,50);
        function draw(){
          const W=cv.clientWidth||360,H=cv.clientHeight||260;
          t+=Number(document.getElementById('sp').value)*0.00035;
          x.clearRect(0,0,W,H);const cx=W/2;
          const exp=(Math.sin(t)+1)/2;
          x.strokeStyle='#80DEEA';x.lineWidth=12;x.beginPath();x.moveTo(cx,12);x.lineTo(cx,H*0.3);x.stroke();
          const rw=W*0.11+exp*W*0.05,rh=H*0.22+exp*H*0.09;
          x.fillStyle='#FF6F91AA';x.strokeStyle='#FF4081';x.lineWidth=3;
          x.beginPath();x.ellipse(cx-W*0.16,H*0.52,rw,rh,0.15,0,6.28);x.fill();x.stroke();
          x.beginPath();x.ellipse(cx+W*0.16,H*0.52,rw,rh,-0.15,0,6.28);x.fill();x.stroke();
          const dy=H*0.82-exp*H*0.11;
          x.strokeStyle='#00E5FF';x.lineWidth=5;x.beginPath();x.moveTo(W*0.12,dy);x.quadraticCurveTo(cx,dy+18,W*0.88,dy);x.stroke();
          for(let i=0;i<12;i++){const px=cx-W*0.25+((i*53+t*90)%(W*0.5)),py=H*0.35+((i*29)%(H*0.3));x.fillStyle=i%2?'#00E5FF':'#FFD600';x.beginPath();x.arc(px,py,4,0,6.28);x.fill();}
          x.fillStyle='#E0F7FA';x.font='12px sans-serif';x.textAlign='center';x.fillText('Diaphragm: '+(exp>0.5?'DOWN (Inhale)':'UP (Exhale)'),cx,H-10);
          requestAnimationFrame(draw);
        }draw();
        </script></body></html>
    """.trimIndent()

    private fun engineHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>⚙️ 4-Stroke Engine Simulator</h2>
        <canvas id="c"></canvas>
        <div class="row"><label>RPM</label><input id="rpm" type="range" min="10" max="100" value="45"></div>
        <div class="box" id="st">Stroke: Intake -> Compression -> Power -> Exhaust</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let ang=0;
        function fit(){cv.width=innerWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
        addEventListener('resize',fit);setTimeout(fit,50);
        function draw(){
          const W=cv.clientWidth||360,H=cv.clientHeight||260,cx=W/2;
          ang+=Number(document.getElementById('rpm').value)*0.004;
          x.clearRect(0,0,W,H);
          x.strokeStyle='#00E5FF';x.lineWidth=3;x.strokeRect(cx-75,H*0.1,150,H*0.55);
          const py=H*0.2+Math.sin(ang)*H*0.16;
          x.fillStyle='#80DEEA';x.fillRect(cx-68,py,136,24);
          x.strokeStyle='#FFD600';x.lineWidth=4;x.beginPath();x.arc(cx,H*0.82,18,0,6.28);x.stroke();
          const px=cx+Math.cos(ang)*18,py2=H*0.82+Math.sin(ang)*18;
          x.beginPath();x.moveTo(cx,py+24);x.lineTo(px,py2);x.stroke();
          const s=Math.floor((ang/Math.PI)%4);
          const names=['INTAKE','COMPRESSION','POWER (Spark)','EXHAUST'];
          if(s==2){x.fillStyle='#FFD600';x.beginPath();x.arc(cx,py-8,11,0,6.28);x.fill();}
          document.getElementById('st').innerText='Stroke: '+names[s];
          requestAnimationFrame(draw);
        }draw();
        </script></body></html>
    """.trimIndent()

    private fun chemicalHtml(reactants: String): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>🧪 Chemical Mixer</h2>
        <div class="row"><input id="a" value="${reactants.replace("\"","")}" style="flex:1;padding:8px;border-radius:8px;border:1px solid #00E5FF;background:#111631;color:#fff"><button onclick="mix()">MIX</button></div>
        <canvas id="c"></canvas>
        <div class="box" id="out">Reactants daal kar MIX dabao.</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let bubbles=[],color='#00E5FF',flash=0;
        function fit(){cv.width=innerWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
        addEventListener('resize',fit);setTimeout(fit,50);
        function mix(){
          const q=document.getElementById('a').value.toLowerCase();bubbles=[];flash=50;
          if((q.includes('hcl')&&q.includes('naoh'))||(q.includes('acid')&&q.includes('base'))){
            color='#00E5FF';document.getElementById('out').innerHTML='<b>HCl + NaOH → NaCl + H2O</b><br>Neutralization: Salt + Water + Heat.';
          }else if(q.includes('zn')&&q.includes('hcl')){
            color='#FFD600';document.getElementById('out').innerHTML='<b>Zn + 2HCl → ZnCl2 + H2↑</b><br>Hydrogen gas bubbles.';
          }else if(q.includes('nahco3')||q.includes('baking')){
            color='#FF6F91';document.getElementById('out').innerHTML='<b>NaHCO3 + Acid → CO2↑ + H2O + Salt</b><br>CO2 fizz bubbles.';
          }else{
            color='#B388FF';document.getElementById('out').innerHTML='Mixture: <b>'+document.getElementById('a').value+'</b>';
          }
          for(let i=0;i<28;i++)bubbles.push({x:60+Math.random()*220,y:220,vy:1+Math.random()*3,r:2+Math.random()*4});
        }
        function draw(){
          const W=cv.clientWidth||360,H=cv.clientHeight||260,cx=W/2;
          x.clearRect(0,0,W,H);
          x.strokeStyle='#00E5FF';x.lineWidth=3;x.beginPath();x.moveTo(cx-80,30);x.lineTo(cx-70,H-20);x.lineTo(cx+70,H-20);x.lineTo(cx+80,30);x.stroke();
          x.fillStyle=color+'66';x.beginPath();x.moveTo(cx-72,H*0.5);x.lineTo(cx+72,H*0.5);x.lineTo(cx+68,H-22);x.lineTo(cx-68,H-22);x.fill();
          bubbles.forEach(b=>{b.y-=b.vy;if(b.y<H*0.5)b.y=H-22;x.fillStyle='#fff';x.beginPath();x.arc(b.x,b.y,b.r,0,6.28);x.fill();});
          if(flash>0){x.fillStyle='rgba(255,214,0,'+(flash/100)+')';x.fillRect(0,0,W,H);flash--;}
          requestAnimationFrame(draw);
        }draw();
        </script></body></html>
    """.trimIndent()

    private fun heartHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>❤️ Heart Pumping Simulator</h2><canvas id="c"></canvas>
        <div class="box">Right: Deoxygenated -> Lungs | Left: Oxygenated -> Body</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let t=0;
        function fit(){cv.width=innerWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
        addEventListener('resize',fit);setTimeout(fit,50);
        function draw(){
          const W=cv.clientWidth||360,H=cv.clientHeight||260,cx=W/2,cy=H/2;
          t+=0.06;x.clearRect(0,0,W,H);const s=1+Math.sin(t)*0.08;
          x.save();x.translate(cx,cy);x.scale(s,s);
          x.fillStyle='#E91E63';x.beginPath();x.arc(-32,-12,44,0,6.28);x.arc(32,-12,44,0,6.28);x.fill();
          x.beginPath();x.moveTo(-74,-4);x.lineTo(0,85);x.lineTo(74,-4);x.fill();x.restore();
          x.fillStyle='#00E5FF';x.font='12px sans-serif';x.textAlign='center';x.fillText('Beat: '+(Math.sin(t)>0?'PUMP':'FILL'),cx,H-10);
          requestAnimationFrame(draw);
        }draw();</script></body></html>
    """.trimIndent()

    private fun gearHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>⚙️ Gear Mechanism</h2><canvas id="c"></canvas>
        <div class="box">Driver Gear (Cyan) -> Driven Gear (Yellow) opposite direction 1.5x speed</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let a=0;
        function fit(){cv.width=innerWidth*devicePixelRatio;cv.height=cv.clientHeight*devicePixelRatio;x.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
        addEventListener('resize',fit);setTimeout(fit,50);
        function gear(cx,cy,r,teeth,ang,col){
          x.strokeStyle=col;x.lineWidth=4;x.beginPath();x.arc(cx,cy,r,0,6.28);x.stroke();
          for(let i=0;i<teeth;i++){const th=ang+i*2*Math.PI/teeth;x.beginPath();x.moveTo(cx+Math.cos(th)*r,cy+Math.sin(th)*r);x.lineTo(cx+Math.cos(th)*(r+9),cy+Math.sin(th)*(r+9));x.stroke();}
        }
        function draw(){
          const W=cv.clientWidth||360,H=cv.clientHeight||260,cx=W/2,cy=H/2;
          a+=0.02;x.clearRect(0,0,W,H);
          gear(cx-55,cy,50,12,a,'#00E5FF');gear(cx+55,cy,35,8,-a*1.5,'#FFD600');
          requestAnimationFrame(draw);
        }draw();</script></body></html>
    """.trimIndent()
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SimulationEngine.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SimulationEngine.kt part 2")
