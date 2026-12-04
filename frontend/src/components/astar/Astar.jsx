import { useState, useRef, useEffect } from "react";
import "./Astar.css";

const API = "http://127.0.0.1:8000/api/astar";
const CAMPOS = [
  ["largo", "Largo (m)", 25, .01], ["ancho", "Ancho (m)", 15, .01],
  ["separacion_surcos", "Separación de surcos (m)", 1.5, .01, 1.2, 1.5],
  ["separacion_plantas", "Separación de plantas (m)", .5, .01, .2, .55],
  ["separacion_bloques", "Separación de bloques (m)", 1.5, .01, 0],
  ["margen_perimetral", "Margen perimetral (m)", 1.5, .01, 0],
  ["bloques_longitudinales", "Bloques longitudinales", 3, 1, 1],
  ["bloques_transversales", "Bloques transversales", 3, 1, 1],
];
const COLORES = { alta: "#dc2626", media: "#d97706", baja: "#2563eb" };
const clave = ([f,c]) => `${f},${c}`;
const numero = (n, dec = 2) => Number(n).toLocaleString("es-MX", {maximumFractionDigits: dec});
async function solicitar(endpoint, datos) {
  const r = await fetch(`${API}/${endpoint}`, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(datos)});
  const json = await r.json();
  if (!r.ok) throw new Error(typeof json.detail === "string" ? json.detail : Array.isArray(json.detail) ? json.detail.map(e => `${e.loc.join(".")}: ${e.msg}`).join("; ") : "Error del servidor");
  return json;
}

export default function Astar() {
  const [config, setConfig] = useState(Object.fromEntries(CAMPOS.map(([k,,v])=>[k,String(v)])));
  const [generada, setGenerada] = useState(null);
  const [base, setBase] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [prioridades, setPrioridades] = useState({});
  const [obstaculos, setObstaculos] = useState({});
  const [inicio, setInicio] = useState(null);
  const [herramienta, setHerramienta] = useState("prioridad");
  const [prioridad, setPrioridad] = useState("alta");
  const [plantas, setPlantas] = useState(2);
  const [zoom, setZoom] = useState(1);
  const [ocupado, setOcupado] = useState("");
  const [error, setError] = useState("");
  const [aviso, setAviso] = useState("");
  const canvas = useRef(null);
  const p = base?.parcela;
  const seleccionados = base?.cultivos.flatMap(b=>b.surcos).filter(s=>prioridades[s.id]) || [];
  const cantidad = seleccionados.length * Number(plantas);
  const maxPlantas = seleccionados.length ? Math.min(...seleccionados.map(s=>s.plantas.length)) : 18;
  const muestreoValido = Number.isInteger(Number(plantas)) && Number(plantas)>=1 && Number(plantas)<=maxPlantas;
  const escala = p ? Math.min(760/p.columnas, 850/p.filas, 12) : 1;
  const sucio = generada && CAMPOS.some(([k])=>Number(config[k])!==generada[k] || config[k]==="");
  function limpiar() {setResultado(null);setError("");setAviso("");}
  async function generar(e) {
    e.preventDefault(); setError("");setAviso("");setOcupado("Generando parcela…");
    try {
      const datos = Object.fromEntries(CAMPOS.map(([k])=>[k,Number(config[k])]));
      const r = await solicitar("parcela",datos);
      setBase(r);setGenerada(datos);setResultado(null);setPrioridades({});setObstaculos({});
      setInicio(r.parcela.matriz[0][0]===0?[0,0]:null);setPlantas(Math.min(2,...r.cultivos.flatMap(b=>b.surcos.map(s=>s.plantas.length))));setZoom(1);
      setAviso(r.mensaje);
    } catch(e) {setError(e.message);} finally {setOcupado("");}
  }
  function asignar(id, valor) {limpiar();setPrioridades(a=>{const n={...a};if(valor==="ninguna")delete n[id];else n[id]=valor;return n;});}
  function editar(e) {
    if (!p || ocupado || sucio) return;
    const rect=canvas.current.getBoundingClientRect();
    const c=Math.floor((e.clientX-rect.left)/rect.width*p.columnas), f=Math.floor((e.clientY-rect.top)/rect.height*p.filas);
    if(f<0||c<0||f>=p.filas||c>=p.columnas)return;
    const pos=[f,c], k=clave(pos), tipo=p.matriz[f][c];
    if(herramienta==="prioridad") {
      const x=(e.clientX-rect.left)/rect.width*p.columnas*p.resolucion;
      const y=(e.clientY-rect.top)/rect.height*p.filas*p.resolucion;
      const b=base.cultivos.find(b=>y>=b.y&&y<=b.y+b.largo&&x>=b.x&&x<=b.x+b.ancho);
      const s=b?.surcos.find(s=>Math.abs(s.x-x)<=.3);
      if(!s){setError("Haz clic sobre una cama de cultivo para asignar prioridad.");return;}
      asignar(s.id,prioridad);return;
    }
    if(tipo!==0){setError("Selecciona un pasillo disponible.");return;}
    if(herramienta==="inicio") {
      if(obstaculos[k]){setError("El inicio no puede estar sobre un obstáculo.");return;}
      limpiar();setInicio(pos);return;
    }
    if(herramienta!=="borrar"&&inicio&&clave(inicio)===k){setError("No puedes bloquear el inicio.");return;}
    limpiar();setObstaculos(a=>{const n={...a};if(herramienta==="borrar")delete n[k];else n[k]={posicion:pos,tipo:herramienta};return n;});
  }
  async function calcular(e) {
    e.preventDefault();if(!inicio||sucio||cantidad<1||cantidad>18||!muestreoValido||ocupado)return;
    limpiar();setOcupado("Calculando ruta…");
    try {
      const r=await solicitar("ruta",{...generada,inicio,plantas_por_surco:Number(plantas),prioridades,obstaculos:Object.values(obstaculos)});
      setResultado(r);setAviso(r.mensaje);
    } catch(e){setError(e.message);}finally{setOcupado("");}
  }
  useEffect(()=>{
    if(!p||!canvas.current)return;
    const el=canvas.current, ctx=el.getContext("2d");
    const w=p.columnas*escala*zoom,h=p.filas*escala*zoom;
    const dpr=Math.min(window.devicePixelRatio||1,2,4096/Math.max(w,h));
    el.width=Math.ceil(w*dpr);el.height=Math.ceil(h*dpr);el.style.width=`${w}px`;el.style.height=`${h}px`;
    ctx.setTransform(el.width/p.columnas,0,0,el.height/p.filas,0,0);
    const res=p.resolucion;
    ctx.fillStyle="#f1ead9";ctx.fillRect(0,0,p.columnas,p.filas);
    for(let f=0;f<p.filas;f++)for(let c=0;c<p.columnas;c++)if(p.matriz[f][c]===1){ctx.fillStyle="#b8c9a4";ctx.fillRect(c,f,1,1);}
    for(const b of base.cultivos){
      ctx.strokeStyle="#64748b";ctx.lineWidth=.18;ctx.setLineDash([1,1]);ctx.strokeRect(b.x/res,b.y/res,b.ancho/res,b.largo/res);ctx.setLineDash([]);
      for(const s of b.surcos){
        const color=COLORES[prioridades[s.id]] || "#94a3b8";
        ctx.globalAlpha=.38;ctx.fillStyle=color;ctx.fillRect((s.x-.3)/res,b.y/res,.6/res,b.largo/res);ctx.globalAlpha=1;
        for(const planta of s.plantas){ctx.beginPath();ctx.arc(planta.x/res,planta.y/res,Math.min(.12/res,.42/res),0,Math.PI*2);ctx.fillStyle="#166534";ctx.fill();}
      }
      ctx.fillStyle="#334155";ctx.font=`${Math.max(2, 11/(escala*zoom))}px sans-serif`;ctx.fillText(b.id,b.x/res,(b.y-.12)/res);
    }
    for(const o of Object.values(obstaculos)){const [f,c]=o.posicion;ctx.fillStyle=o.tipo==="fijo"?"#334155":"#a855f7";ctx.fillRect(c,f,1,1);}
    const ruta=resultado?.ruta||[];
    const edges=new Set(ruta.slice(1).map((b,i)=>`${clave(ruta[i])}>${clave(b)}`));
    const tramos=ruta.slice(1).map((b,i)=>{const a=ruta[i],dx=b[1]-a[1],dy=b[0]-a[0],off=edges.has(`${clave(b)}>${clave(a)}`)?.18:0;return {x:a[1]+.5-dy*off,y:a[0]+.5+dx*off,ex:b[1]+.5-dy*off,ey:b[0]+.5+dx*off,dx,dy};});
    if(tramos.length){ctx.beginPath();ctx.moveTo(tramos[0].x,tramos[0].y);for(const t of tramos){ctx.lineTo(t.x,t.y);ctx.lineTo(t.ex,t.ey);}ctx.strokeStyle="#fff";ctx.lineWidth=.65;ctx.stroke();ctx.strokeStyle="#0f766e";ctx.lineWidth=.35;ctx.stroke();
      for(let i=0;i<tramos.length;i+=Math.max(3,Math.round(.7/res))){const t=tramos[i],x=t.ex,y=t.ey;ctx.beginPath();ctx.moveTo(x+t.dx*.65,y+t.dy*.65);ctx.lineTo(x-t.dx*.45-t.dy*.45,y-t.dy*.45+t.dx*.45);ctx.lineTo(x-t.dx*.45+t.dy*.45,y-t.dy*.45-t.dx*.45);ctx.closePath();ctx.fillStyle="#0f766e";ctx.fill();}}
    function marca(pos,color,texto){const [f,c]=pos;const radio=Math.max(.8,7/(escala*zoom));ctx.beginPath();ctx.arc(c+.5,f+.5,radio,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();ctx.strokeStyle="#fff";ctx.lineWidth=.25;ctx.stroke();ctx.fillStyle="#fff";ctx.font=`bold ${radio*1.15}px sans-serif`;ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(texto,c+.5,f+.5);ctx.textAlign="start";ctx.textBaseline="alphabetic";}
    resultado?.puntos_visitados?.forEach((v,i)=>marca(v.posicion,COLORES[v.prioridad],String(i+1)));
    if(inicio)marca(inicio,"#111827","I");
  },[p,base,prioridades,obstaculos,inicio,resultado,zoom,escala]);
  return <main className="contenedor astar-nuevo">
    <h2>Planificación de rutas con A*</h2>
    <form className="astar-panel" onSubmit={generar}>
      <h3>1. Configuración del terreno</h3>
      <fieldset disabled={!!ocupado} className="astar-campos">{CAMPOS.map(([k,label,,step,min=.01,max])=><label key={k}>{label}<input required type="number" step={step} min={min} max={max} value={config[k]} onChange={e=>setConfig(a=>({...a,[k]:e.target.value}))}/></label>)}</fieldset>
      <button disabled={!!ocupado}>Generar parcela</button>{sucio&&<p>Configuración modificada. Genera nuevamente la parcela para aplicar los cambios.</p>}
    </form>
    {base&&<><section className="astar-panel"><h3>2. Editor de parcela</h3>
      <div className="astar-metricas">{[["Superficie",`${numero(p.superficie_m2)} m²`],["Hectáreas",`${numero(p.hectareas,4)} ha`],["Resolución",`${p.resolucion} m`],["Cuadrícula",`${p.filas} × ${p.columnas}`],["Bloques",base.total_bloques],["Surcos",base.total_surcos],["Plantas",base.total_plantas]].map(([k,v])=><div key={k}><small>{k}</small><strong>{v}</strong></div>)}</div>
      <fieldset disabled={!!ocupado||!!sucio} className="astar-tools">{[["prioridad","Prioridad de surco"],["inicio","Inicio"],["fijo","Obstáculo fijo"],["temporal","Obstáculo temporal"],["borrar","Borrar obstáculo"]].map(([k,v])=><button key={k} type="button" className={herramienta===k?"astar-activo":""} onClick={()=>setHerramienta(k)}>{v}</button>)}<label>Prioridad <select value={prioridad} onChange={e=>setPrioridad(e.target.value)}><option value="ninguna">Sin prioridad</option>{Object.keys(COLORES).map(k=><option key={k} value={k}>{k}</option>)}</select></label><button type="button" onClick={()=>{limpiar();setObstaculos({});}}>Quitar obstáculos</button><button type="button" onClick={()=>{limpiar();setPrioridades({});}}>Quitar todas las prioridades</button></fieldset>
      <p>Selecciona una herramienta y haz clic en el mapa. Para quitar la prioridad de un surco, elige Sin prioridad. Los obstáculos ocupan una celda de {p.resolucion} m.</p>
      <div className="astar-leyenda">{[["Sin prioridad","#94a3b8"],["Alta",COLORES.alta],["Media",COLORES.media],["Baja",COLORES.baja],["Planta","#166534"],["Fijo","#334155"],["Temporal","#a855f7"],["Ruta","#0f766e"]].map(([k,v])=><span key={k}><i style={{background:v}}/>{k}</span>)}</div>
      <label>Zoom: {zoom}× <input type="range" min="1" max="4" step=".5" value={zoom} onChange={e=>setZoom(Number(e.target.value))}/></label>
      <div className="astar-mapa"><canvas ref={canvas} onClick={editar} aria-label="Mapa interactivo de la parcela"/></div>
      <details><summary>Asignar prioridades por identificador de surco</summary><div className="astar-campos">{base.cultivos.flatMap(b=>b.surcos.map(s=><label key={s.id}>{s.id}<select disabled={!!ocupado||!!sucio} value={prioridades[s.id]||"ninguna"} onChange={e=>asignar(s.id,e.target.value)}><option value="ninguna">Sin prioridad</option>{Object.keys(COLORES).map(k=><option key={k} value={k}>{k}</option>)}</select></label>))}</div></details>
      <p>Inicio: {inicio?clave(inicio):"Sin seleccionar"} · Obstáculos: {Object.keys(obstaculos).length}</p>
    </section><form className="astar-panel" onSubmit={calcular}><h3>3. Planificación de inspección</h3><fieldset disabled={!!ocupado||!!sucio} className="astar-campos">
      <label>Plantas por surco<input type="number" required min="1" max={maxPlantas} step="1" value={plantas} onChange={e=>{limpiar();setPlantas(e.target.value);}}/></label>
      </fieldset>
      <div className="astar-seleccion"><p>Surcos seleccionados: <strong>{seleccionados.length}</strong></p><p>Objetivos: <strong>{cantidad} / 18</strong></p></div>{!seleccionados.length&&<p>Asigna prioridad a uno o más surcos para calcular la ruta.</p>}{!muestreoValido&&<p className="astar-error">Selecciona entre 1 y {maxPlantas} plantas por surco.</p>}{cantidad>18&&<p className="astar-error">Reduce el muestreo: máximo 18 objetivos.</p>}
      <button disabled={!!ocupado||!!sucio||!inicio||cantidad<1||cantidad>18||!muestreoValido}>Calcular ruta</button>
    </form></>}
    {ocupado&&<p role="status">{ocupado}</p>}{error&&<p role="alert" className="astar-error">{error}</p>}{aviso&&<p role="status">{aviso}</p>}
    {resultado&&<section className="astar-panel"><h3>4. Resultados de inspección</h3><div className="astar-metricas">{[["Objetivos visitados",`${resultado.puntos_visitados.length}/${resultado.puntos_inspeccion.length}`],["Distancia",`${numero(resultado.distancia_metros)} m`],["Movimientos",resultado.movimientos],["Costo ponderado",numero(resultado.costo_ponderado)],["Estados expandidos",numero(resultado.estados_expandidos,0)],["Estados descubiertos",numero(resultado.estados_descubiertos,0)],["Clausura métrica",`${numero(resultado.tiempo_clausura,3)} s`],["Búsqueda",`${numero(resultado.tiempo_segundos,3)} s`],["Tiempo total",`${numero(resultado.tiempo_total,3)} s`]].map(([k,v])=><div key={k}><small>{k}</small><strong>{v}</strong></div>)}</div><h4>Orden de inspección</h4><div className="astar-tabla"><table><thead><tr><th>Orden</th><th>Planta</th><th>Surco</th><th>Prioridad</th><th>Celda</th></tr></thead><tbody>{resultado.puntos_visitados.map((v,i)=><tr key={v.id}><td>{i+1}</td><td>{v.id}</td><td>{v.id_surco}</td><td><span className="astar-prioridad" style={{background:COLORES[v.prioridad]}}>{v.prioridad}</span></td><td>{clave(v.posicion)}</td></tr>)}</tbody></table></div><p>Ruta abierta sobre caminos precalculados. Los pesos de prioridad son parámetros del prototipo.</p></section>}
  </main>;
}
