import io
import datetime as dt
import streamlit as st
from pypdf import PdfReader, PdfWriter

st.set_page_config(page_title="Juntar PDFs", page_icon="📎", layout="centered")

st.title("📎 Juntar PDFs (Merge)")
st.caption("Carrega vários PDFs, organiza a ordem e descarrega um único ficheiro.")

with st.expander("Como funciona", expanded=False):
    st.markdown(
        "- Carrega 2 ou mais ficheiros PDF.\n"
        "- Ajusta a ordem (alterando o número da posição).\n"
        "- Clica em **Juntar PDFs** para gerar o ficheiro final."
    )

uploaded_files = st.file_uploader(
    "Carrega os teus PDFs (mínimo 2)",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    # Construir tabela para ordenar
    rows = [
        {"Ficheiro": f.name, "Posição": i + 1}
        for i, f in enumerate(uploaded_files)
    ]
    st.write("### Ordena os ficheiros")
    edited_rows = st.data_editor(
        rows,
        num_rows="dynamic",
        hide_index=True,
        use_container_width=True,
        disabled=["Ficheiro"],
        column_config={
            "Posição": st.column_config.NumberColumn(
                "Posição",
                min_value=1,
                max_value=len(rows),
                step=1,
                help="Define a ordem dos PDFs no resultado final"
            )
        }
    )

    # Validar ordem
    try:
        order = [int(r["Posição"]) for r in edited_rows]
        if sorted(order) != list(range(1, len(uploaded_files) + 1)):
            st.warning("As posições devem ser números de 1 a {} sem repetições.".format(len(uploaded_files)))
            valid_order = False
        else:
            valid_order = True
    except Exception:
        st.warning("Certifica-te de que todas as posições são números válidos.")
        valid_order = False

    if len(uploaded_files) < 2:
        st.info("Carrega pelo menos 2 PDFs para continuar.")
        valid_order = False

    if st.button("🔗 Juntar PDFs", type="primary", disabled=not valid_order):
        with st.spinner("A juntar…"):
            try:
                files_by_pos = {int(r["Posição"]): r["Ficheiro"] for r in edited_rows}
                ordered_files = [None] * len(uploaded_files)
                name_to_file = {f.name: f for f in uploaded_files}
                for pos, name in files_by_pos.items():
                    ordered_files[pos - 1] = name_to_file[name]

                writer = PdfWriter()
                page_count_total = 0
                warnings = []

                for f in ordered_files:
                    try:
                        reader = PdfReader(f)
                        if reader.is_encrypted:
                            warnings.append(f"⚠️ O ficheiro **{f.name}** está encriptado e foi ignorado.")
                            continue
                        for page in reader.pages:
                            writer.add_page(page)
                        page_count_total += len(reader.pages)
                    except Exception as e:
                        warnings.append(f"⚠️ Não foi possível ler **{f.name}** ({e}). Ignorado.")

                if page_count_total == 0:
                    st.error("Não foi possível juntar nenhum PDF válido.")
                else:
                    out_buffer = io.BytesIO()
                    writer.write(out_buffer)
                    out_buffer.seek(0)
                    writer.close()

                    out_name = f"juncao_pdfs_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    st.success(f"Concluído! Páginas combinadas: {page_count_total}")
                    if warnings:
                        st.info("\n".join(warnings))

                    st.download_button(
                        label="⬇️ Descarregar PDF Final",
                        data=out_buffer,
                        file_name=out_name,
                        mime="application/pdf",
                        use_container_width=True,
                    )
            except Exception as e:
                st.error(f"Ocorreu um erro ao juntar os PDFs: {e}")
else:
    st.info("Carrega ficheiros PDF para começar.")
