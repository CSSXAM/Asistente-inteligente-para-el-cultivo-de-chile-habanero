import { useState, useEffect } from "react";
import "./Fuzzy.css";

const API_URL = "http://127.0.0.1:8000/api/fuzzy/riego";

const RANGOS_URL = "http://127.0.0.1:8000/api/fuzzy/rangos";

const HISTORIAL_URL = "http://127.0.0.1:8000/api/fuzzy/historial";

const ETAPAS = [
  { id: 1, nombre: "Vivero", clave: "vivero" },
  { id: 2, nombre: "Trasplante", clave: "trasplante" },
  { id: 3, nombre: "Vegetativo", clave: "vegetativo" },
  { id: 4, nombre: "Floración", clave: "floracion" },
  { id: 5, nombre: "Fructificación", clave: "fructificacion" },
  { id: 6, nombre: "Cosecha", clave: "cosecha" },
];

// Etiqueta visual según la referencia de la etapa y las funciones de pertenencia.
// En caso de empate se conserva la primera categoría.
function categoriaHumedad(valor, refMin, refMax) {
  const h = Number(valor);
  // Etiquetas visuales relativas a la referencia experimental de la etapa.
  if (h > refMax) return "Humedad elevada";
  if (h >= refMin) return "Recomendada";
  const grados = [
    ["Muy seca", Math.max(0, Math.min(1, (35 - h) / 15))],
    ["Seca", Math.max(0, Math.min((h - 20) / 20, (60 - h) / 20))],
    ["Moderada", Math.max(0, Math.min((h - 45) / 20, (80 - h) / 15))],
    ["Óptima", Math.max(0, Math.min(1, (h - 70) / 10, (95 - h) / 5))],
    ["Muy húmeda", Math.max(0, Math.min(1, (h - 90) / 5))],
  ];
  const categoria = grados.reduce((mejor, actual) => actual[1] > mejor[1] ? actual : mejor)[0];
  return categoria === "Óptima" || categoria === "Muy húmeda" ? "Inferior a la referencia" : categoria;
}

function nombreEtapa(clave) {
  return ETAPAS.find((item) => item.clave === clave)?.nombre ?? clave;
}

function formatearFecha(fecha) {
  const [dia, hora] = fecha.split("T");
  return `${dia.split("-").reverse().join("/")} ${hora ?? ""}`;
}

export default function Fuzzy() {
  const [humedad, setHumedad] = useState("");
  const [temperatura, setTemperatura] = useState("");
  const [etapa, setEtapa] = useState("");

  const [rangos, setRangos] = useState(null);
  const [errorRangos, setErrorRangos] = useState("");
  const [revisionRangos, setRevisionRangos] = useState(0);
  const rango = rangos?.[etapa];

  useEffect(() => {
    const control = new AbortController();
    fetch(RANGOS_URL, { signal: control.signal })
      .then((r) => {
        if (!r.ok) throw new Error("No fue posible cargar los rangos.");
        return r.json();
      })
      .then((datos) => {
        if (!ETAPAS.every(({ id }) => datos?.[id]?.recomendado)) throw new Error("Actualiza el backend: faltan los rangos de referencia.");
        if (!control.signal.aborted) setRangos(datos);
      })
      .catch((err) => {
        if (!control.signal.aborted) setErrorRangos(err.message);
      });
    return () => control.abort();
  }, [revisionRangos]);

  function cambiarEtapa(valor) {
    setEtapa(valor);
    setHumedad("");
    setTemperatura("");
    setResultado(null);
    setError("");
  }

  function opciones(min, max, unidad, refMin, refMax) {
    const grupos = [[], [], []];
    for (let valor = min; valor <= max; valor++) {
      const grupo = valor < refMin ? 0 : valor > refMax ? 2 : 1;
      grupos[grupo].push(
        <option key={valor} value={valor}>
          {valor} {unidad}{unidad === "%" ? ` — ${categoriaHumedad(valor, refMin, refMax)}` : ""}
        </option>
      );
    }
    return ["Inferior a la referencia", "Referencia recomendada", "Superior a la referencia"]
      .map((nombre, i) => grupos[i].length > 0 && (
        <optgroup key={nombre} label={nombre}>{grupos[i]}</optgroup>
      ));
  }

  function referenciaCampo(valor, nombre, unidad) {
    if (!rango?.recomendado) return null;
    const min = rango.recomendado[`${nombre}_min`];
    const max = rango.recomendado[`${nombre}_max`];
    const estado = valor === "" ? "" : Number(valor) < min ? "inferior" : Number(valor) > max ? "superior" : "dentro";
    return (
      <div className="fuzzy-reference">
        <small>Evaluación: {rango[`${nombre}_min`]}–{rango[`${nombre}_max`]} {unidad}</small>
        <small>Referencia experimental: {min}–{max} {unidad}</small>
        {nombre === "temperatura" && etapa === "1" && <small>Referencia térmica de germinación.</small>}
        {estado && <small className={estado === "dentro" ? "fuzzy-reference-ok" : "fuzzy-reference-warning"}>
          {estado === "dentro" ? "Dentro del intervalo de referencia." : `Valor ${estado} al intervalo de referencia.`}
        </small>}
      </div>
    );
  }

  const [resultado, setResultado] = useState(null);
  const [calculando, setCalculando] = useState(false);
  const [error, setError] = useState("");

  const [historial, setHistorial] = useState([]);
  const [cargandoHistorial, setCargandoHistorial] = useState(true);
  const [errorHistorial, setErrorHistorial] = useState("");
  const [revisionHistorial, setRevisionHistorial] = useState(0);

  function actualizarHistorial() {
    setCargandoHistorial(true);
    setErrorHistorial("");
    setRevisionHistorial((revision) => revision + 1);
  }

  useEffect(() => {
    const control = new AbortController();

    fetch(HISTORIAL_URL, { signal: control.signal })
      .then((respuesta) => {
        if (!respuesta.ok) {
          throw new Error("No fue posible consultar el historial.");
        }
        return respuesta.json();
      })
      .then((datos) => {
        if (!Array.isArray(datos)) {
          throw new Error("El historial recibido no es válido.");
        }
        if (!control.signal.aborted) setHistorial(datos);
      })
      .catch((err) => {
        if (!control.signal.aborted) setErrorHistorial(err.message);
      })
      .finally(() => {
        if (!control.signal.aborted) setCargandoHistorial(false);
      });

    return () => control.abort();
  }, [revisionHistorial]);

  const minutos = resultado?.minutos_riego ?? 0;
  const porcentaje = (minutos / 60) * 100;

  async function calcularRiego(event) {
    event.preventDefault();

    setError("");
    setResultado(null);

    if (!rango || humedad === "" || temperatura === "" ||
        !Number.isInteger(Number(humedad)) ||
        !Number.isInteger(Number(temperatura)) ||
        Number(humedad) < rango.humedad_min || Number(humedad) > rango.humedad_max ||
        Number(temperatura) < rango.temperatura_min || Number(temperatura) > rango.temperatura_max) {
      setError("Selecciona valores válidos para la etapa fenológica.");
      return;
    }

    setCalculando(true);

    try {
      const respuesta = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          humedad: Number(humedad),
          temperatura: Number(temperatura),
          etapa: Number(etapa),
        }),
      });

      const datos = await respuesta.json();

      if (!respuesta.ok) {
        throw new Error(
          typeof datos.detail === "string"
            ? datos.detail
            : "No fue posible calcular la recomendación."
        );
      }

      setResultado(datos);
      actualizarHistorial();
    } catch (err) {
      setError(err.message);
    } finally {
      setCalculando(false);
    }
  }

  return (
    <section className="fuzzy-module">
      <header className="fuzzy-header">
        <h2>Controlador difuso de riego</h2>
        <p>Simulación de las condiciones del cultivo</p>
      </header>

      <div className="fuzzy-grid">

        {/* Panel de configuración */}

        <form
          className="fuzzy-panel"
          onSubmit={calcularRiego}
        >
          <h3>Configuración del cultivo</h3>

          {errorRangos ? (
            <div role="alert">
              <p className="fuzzy-error">{errorRangos}</p>
              <button type="button" className="fuzzy-retry" onClick={() => { setErrorRangos(""); setRevisionRangos((r) => r + 1); }}>Reintentar</button>
            </div>
          ) : !rangos && <p>Cargando rangos...</p>}

          <div className="fuzzy-field">
            <label htmlFor="fuzzy-etapa">Etapa fenológica</label>
            <select id="fuzzy-etapa" value={etapa} required disabled={!rangos || calculando}
              onChange={(e) => cambiarEtapa(e.target.value)}>
              <option value="">Selecciona una etapa</option>
              {ETAPAS.map((item) => <option key={item.id} value={item.id}>{item.nombre}</option>)}
            </select>
          </div>

          <div className="fuzzy-field">
            <label htmlFor="fuzzy-humedad">Humedad aprovechable del suelo (%)</label>
            <select id="fuzzy-humedad" value={humedad} required disabled={!rango || calculando}
              onChange={(e) => { setHumedad(e.target.value); setResultado(null); setError(""); }}>
              <option value="">Selecciona la humedad</option>
              {rango && opciones(rango.humedad_min, rango.humedad_max, "%", rango.recomendado.humedad_min, rango.recomendado.humedad_max)}
            </select>
            <small>Porcentaje de agua aprovechable restante.</small>
            {referenciaCampo(humedad, "humedad", "%")}
          </div>

          <div className="fuzzy-field">
            <label htmlFor="fuzzy-temperatura">Temperatura ambiental (°C)</label>
            <select id="fuzzy-temperatura" value={temperatura} required disabled={!rango || calculando}
              onChange={(e) => { setTemperatura(e.target.value); setResultado(null); setError(""); }}>
              <option value="">Selecciona la temperatura</option>
              {rango && opciones(rango.temperatura_min, rango.temperatura_max, "°C", rango.recomendado.temperatura_min, rango.recomendado.temperatura_max)}
            </select>
            {referenciaCampo(temperatura, "temperatura", "°C")}
          </div>
          <p className="fuzzy-range-note">Los intervalos de referencia y evaluación son experimentales; no equivalen a límites biológicos validados.</p>

          <button
            className="fuzzy-button"
            type="submit"
            disabled={calculando || !rango || humedad === "" || temperatura === ""}
          >
            {calculando
              ? "Calculando..."
              : "Calcular recomendación"}
          </button>

          {error && (
            <p className="fuzzy-error" role="alert">
              {error}
            </p>
          )}
        </form>

        {/* Panel de resultados */}

        <div className="fuzzy-panel" aria-live="polite">
          <h3>Recomendación de riego</h3>

          <div className="fuzzy-gauge">
            <svg viewBox="0 0 220 140">

              <path
                className="fuzzy-gauge-background"
                d="M 20 110 A 90 90 0 0 1 200 110"
                pathLength="100"
              />

              <path
                className="fuzzy-gauge-progress"
                d="M 20 110 A 90 90 0 0 1 200 110"
                pathLength="100"
                strokeDasharray={`${porcentaje} 100`}
                opacity={minutos > 0 ? 1 : 0}
              />

              <text
                x="110"
                y="85"
                className="fuzzy-gauge-value"
              >
                {resultado ? minutos.toFixed(2) : "--"}
              </text>

              <text
                x="110"
                y="105"
                className="fuzzy-gauge-unit"
              >
                minutos
              </text>

              <text x="20" y="135" className="fuzzy-gauge-unit">
                0
              </text>

              <text x="200" y="135" className="fuzzy-gauge-unit">
                60
              </text>
            </svg>
          </div>

          <p className="fuzzy-result-status">
            {!resultado
              ? "Esperando condiciones del cultivo"
              : minutos === 0
                ? "No se requiere riego"
                : "Riego recomendado"}
          </p>

          {resultado?.advertencias?.length > 0 && (
            <div role="status" style={{ border: "1px solid #b45309", borderRadius: "8px", padding: "12px", marginBottom: "12px" }}>
              <strong>Advertencias agronómicas</strong>
              {resultado.advertencias.map((aviso, i) => <p key={i}>{aviso}</p>)}
            </div>
          )}

          <div className="fuzzy-result-details">

            <div className="fuzzy-result-item">
              <span>Agua estimada por gotero</span>
              <strong>
                {resultado
                  ? `${resultado.litros_estimados_por_gotero.toFixed(3)} L`
                  : "--"}
              </strong>
            </div>

            <div className="fuzzy-result-item">
              <span>Caudal de referencia</span>
              <strong>
                {resultado
                  ? `${resultado.caudal_litros_hora} L/h`
                  : "--"}
              </strong>
            </div>

            <div className="fuzzy-result-item">
              <span>Etapa evaluada</span>
              <strong>
                {resultado
                  ? nombreEtapa(resultado.etapa)
                  : "--"}
              </strong>
            </div>

          </div>
        </div>
      </div>

      {/* Historial de recomendaciones */}

      <div className="fuzzy-panel fuzzy-history">
        <h3>Historial de recomendaciones</h3>

        <div className="fuzzy-table-container">
          <table>
            <thead>
              <tr>
                <th>Fecha</th>
                <th>Humedad</th>
                <th>Temperatura</th>
                <th>Etapa</th>
                <th>Tiempo de riego</th>
                <th>Agua por gotero</th>
              </tr>
            </thead>

            <tbody>
              {cargandoHistorial ? (
                <tr>
                  <td colSpan="6" className="fuzzy-empty">Cargando historial...</td>
                </tr>
              ) : errorHistorial ? (
                <tr>
                  <td colSpan="6" className="fuzzy-empty">
                    <p className="fuzzy-error" role="alert">{errorHistorial}</p>
                    <button type="button" className="fuzzy-retry" onClick={actualizarHistorial}>
                      Reintentar
                    </button>
                  </td>
                </tr>
              ) : historial.length === 0 ? (
                <tr>
                  <td colSpan="6" className="fuzzy-empty">No hay recomendaciones registradas.</td>
                </tr>
              ) : (
                historial.map((registro) => (
                  <tr key={registro.id}>
                    <td>{formatearFecha(registro.fecha_registro)}</td>
                    <td>{registro.humedad} %</td>
                    <td>{registro.temperatura} °C</td>
                    <td>{nombreEtapa(registro.etapa)}</td>
                    <td>{Number(registro.minutos_riego).toFixed(2)} min</td>
                    <td>{Number(registro.litros_estimados_por_gotero).toFixed(3)} L</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}