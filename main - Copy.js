let priceChart=null, rsiChart=null, macdChart=null, volChart=null;

async function fetchJSON(url){const res=await fetch(url); return await res.json();}

async function updatePriceChart(){
    const data=await fetchJSON("/api/price");
    const labels=data.map(d=>new Date(d.time).toLocaleTimeString());
    const values=data.map(d=>d.price);
    const ctx=document.getElementById("priceChart").getContext("2d");
    if(priceChart) priceChart.destroy();
    priceChart=new Chart(ctx,{type:"line",data:{labels,datasets:[{label:"BTC/USDT",data:values,borderColor:"blue",borderWidth:1.5,pointRadius:0}]},options:{scales:{x:{display:true},y:{display:true}},plugins:{legend:{display:false}}}});
}

async function updateCharts(){
    const data=await fetchJSON("/api/chart_analysis");
    const rsiLabels=data.rsi.map(d=>new Date(d.time).toLocaleTimeString());
    const rsiValues=data.rsi.map(d=>d.rsi);
    const macdValues=data.macd.map(d=>d.macd);
    const volValues=data.volatility.map(d=>d.vol);

    if(rsiChart) rsiChart.destroy();
    rsiChart=new Chart(document.getElementById("rsiChart"),{type:"line",data:{labels:rsiLabels,datasets:[{label:"RSI",data:rsiValues,borderColor:"green",borderWidth:1.5,pointRadius:0}]},options:{plugins:{legend:{display:false}}}});
    
    if(macdChart) macdChart.destroy();
    macdChart=new Chart(document.getElementById("macdChart"),{type:"line",data:{labels:rsiLabels,datasets:[{label:"MACD",data:macdValues,borderColor:"red",borderWidth:1.5,pointRadius:0}]},options:{plugins:{legend:{display:false}}}});
    
    if(volChart) volChart.destroy();
    volChart=new Chart(document.getElementById("volChart"),{type:"line",data:{labels:rsiLabels,datasets:[{label:"Volatility",data:volValues,borderColor:"orange",borderWidth:1.5,pointRadius:0}]},options:{plugins:{legend:{display:false}}}});
}

async function updateRLBot(){
    const data=await fetchJSON("/api/rlbot");
    document.getElementById("rl-act").textContent=data.current_action;
    document.getElementById("rl-pos").textContent=data.open_positions;
    document.getElementById("rl-confidence").textContent=(data.confidence*100).toFixed(0)+"%";
    document.getElementById("rl-pnl").textContent=data.pnl;
    const ul=document.getElementById("rl-last5");
    ul.innerHTML="";
    data.last_5_actions.forEach(a=>{const li=document.createElement("li");li.textContent=a;ul.appendChild(li);});
}

async function updateDashboardContents(){
    const data=await fetchJSON("/api/dashboard_contents");
    document.getElementById("market-context").textContent=data.market_context;
    document.getElementById("cross-asset").textContent=data.cross_asset_analysis;
    const rec=document.getElementById("recommendations");
    rec.innerHTML=""; data.recommendations.forEach(r=>{const li=document.createElement("li"); li.textContent=r; rec.appendChild(li);});
    const news=document.getElementById("market-news");
    news.innerHTML=""; data.market_news.forEach(n=>{const li=document.createElement("li"); li.textContent=n; news.appendChild(li);});
}

async function updateLogs(){
    const logs=await fetchJSON("/api/logs");
    const box=document.getElementById("logs");
    box.innerHTML="";
    logs.forEach(l=>{const div=document.createElement("div"); div.textContent=`[${l.lvl}] ${l.msg}`; box.appendChild(div);});
}

async function refresh(){await Promise.all([updatePriceChart(),updateCharts(),updateRLBot(),updateDashboardContents(),updateLogs()]);}

refresh();
setInterval(refresh,15000);
