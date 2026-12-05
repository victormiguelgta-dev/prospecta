// Scripts de ligação e de WhatsApp, por categoria. Dá para editar, criar e apagar.
// [dono], [região], [fato]... são espaços para trocar na hora da ligação.
import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";

const VAZIO = { id: null, categoria: "", titulo: "", texto: "" };

export default function Scripts({ avisar }) {
  const [scripts, setScripts] = useState([]);
  const [categoria, setCategoria] = useState("");
  const [editando, setEditando] = useState(null);   // script em edição (ou VAZIO para novo)
  const [carregou, setCarregou] = useState(false);

  const carregar = useCallback(() => {
    api.scripts().then((lista) => { setScripts(lista); setCarregou(true); }).catch((e) => avisar(e.message, "erro"));
  }, [avisar]);

  useEffect(carregar, [carregar]);

  const categorias = [...new Set(scripts.map((s) => s.categoria))];
  const visiveis = categoria ? scripts.filter((s) => s.categoria === categoria) : scripts;
  const grupos = categorias.filter((c) => !categoria || c === categoria)
    .map((c) => ({ nome: c, itens: visiveis.filter((s) => s.categoria === c) }));

  async function copiar(texto) {
    try {
      await navigator.clipboard.writeText(texto);
      avisar("Script copiado");
    } catch {
      avisar("Não consegui copiar. Selecione o texto e copie à mão.", "erro");
    }
  }

  async function salvar(e) {
    e.preventDefault();
    try {
      await api.salvarScript(editando);
      avisar("Script salvo");
      setEditando(null);
      carregar();
    } catch (erro) {
      avisar(erro.message, "erro");
    }
  }

  async function apagar(script) {
    if (!window.confirm(`Apagar o script "${script.titulo}"?`)) return;
    try {
      await api.apagarScript(script.id);
      avisar("Script apagado");
      carregar();
    } catch (erro) {
      avisar(erro.message, "erro");
    }
  }

  return (
    <section className="scripts">
      <header className="lista-topo">
        <h1>Scripts</h1>
        <p className="ajuda">
          Base de roteiros para a ligação e o WhatsApp. Troque [dono], [região] e [fato] na hora; na ficha de cada lead
          as frases já vêm preenchidas para aquele cliente.
        </p>
      </header>

      <div className="filtros">
        <div className="classes" role="group" aria-label="Categoria">
          <button className={`chip${!categoria ? " ativo" : ""}`} onClick={() => setCategoria("")}>Todas</button>
          {categorias.map((c) => (
            <button key={c} className={`chip${categoria === c ? " ativo" : ""}`}
                    onClick={() => setCategoria(categoria === c ? "" : c)}>{c}</button>
          ))}
        </div>
        <button className="btn btn-primario" onClick={() => setEditando({ ...VAZIO, categoria })}>+ Novo script</button>
      </div>

      {editando && (
        <form className="secao form-script" onSubmit={salvar}>
          <h2>{editando.id ? "Editar script" : "Novo script"}</h2>
          <label>Categoria
            <input id="script-categoria" list="script-categorias" value={editando.categoria} required
                   placeholder="Ex.: 4. Objeções" onChange={(e) => setEditando({ ...editando, categoria: e.target.value })} />
            <datalist id="script-categorias">{categorias.map((c) => <option key={c} value={c} />)}</datalist>
          </label>
          <label>Título
            <input id="script-titulo" value={editando.titulo} required placeholder="Ex.: Está muito caro"
                   onChange={(e) => setEditando({ ...editando, titulo: e.target.value })} />
          </label>
          <label>Texto
            <textarea id="script-texto" rows={8} value={editando.texto}
                      onChange={(e) => setEditando({ ...editando, texto: e.target.value })} />
          </label>
          <div className="linha">
            <button className="btn btn-primario">Salvar</button>
            <button type="button" className="btn" onClick={() => setEditando(null)}>Cancelar</button>
          </div>
        </form>
      )}

      {carregou && !scripts.length && <p className="vazio grande">Nenhum script ainda. Clique em “Novo script”.</p>}

      {grupos.map((g) => (
        <section key={g.nome} className="grupo-scripts">
          <h2>{g.nome}</h2>
          <div className="lista-scripts">
            {g.itens.map((s) => (
              <article key={s.id} className="script">
                <header>
                  <h3>{s.titulo}</h3>
                  <div className="linha">
                    <button className="btn" onClick={() => copiar(s.texto)}>Copiar</button>
                    <button className="btn" onClick={() => setEditando(s)}>Editar</button>
                    <button className="btn btn-icone-texto" aria-label={`Apagar ${s.titulo}`} onClick={() => apagar(s)}>×</button>
                  </div>
                </header>
                <p>{s.texto}</p>
              </article>
            ))}
          </div>
        </section>
      ))}
    </section>
  );
}
