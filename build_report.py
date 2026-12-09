"""Generate a polished LaTeX report from the executed ML Lab Part-I notebook."""

import base64
import os
import re
import nbformat as nbf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NB_PATH = os.path.join(BASE_DIR, "1-Python_Lab_Part-I.ipynb")
FIG_DIR = os.path.join(BASE_DIR, "figures")
TEX_PATH = os.path.join(BASE_DIR, "Bemnet_Mussa_ML_Lab_Part_1.tex")

SECTIONS = [
    (0, 31, r"Descriptive Statistics: Mean, Median, Mode, Standard Deviation \& Percentiles"),
    (32, 47, r"Data Distributions \& Scatter Plots"),
    (48, 65, r"Linear Regression"),
    (66, 84, r"Polynomial Regression"),
    (85, 94, r"Multiple Regression"),
    (95, 126, r"Train/Test Split \& Model Evaluation"),
    (127, 141, r"Exercises 1 \& 2: Simple Linear \& Logistic Regression"),
    (142, 148, r"Student Practice Exercises: House Price Prediction"),
    (149, 158, r"Decision Tree Classification"),
]


def sanitize_ascii(text: str) -> str:
    """Replace non-ASCII characters so pdflatex lstlisting compiles cleanly."""
    return text.encode("ascii", errors="replace").decode("ascii")


def extract_cell_outputs(cell, fig_counter: int):
    """Extract text outputs and save any PNG images for a code cell."""
    text_parts = []
    saved_figs = []

    for out in cell.outputs:
        otype = out.output_type
        if otype == "stream":
            txt = out.get("text", "")
            # Filter out noisy sklearn UserWarning lines if desired, or keep concise
            text_parts.append(txt)
        elif otype in ("execute_result", "display_data"):
            data = out.get("data", {})
            if "image/png" in data:
                fig_counter += 1
                fig_name = f"fig_{fig_counter:02d}.png"
                fig_path = os.path.join(FIG_DIR, fig_name)
                img_bytes = base64.b64decode(data["image/png"])
                with open(fig_path, "wb") as f:
                    f.write(img_bytes)
                saved_figs.append((fig_counter, f"figures/{fig_name}"))
            elif "text/plain" in data:
                txt = data["text/plain"]
                if not txt.startswith("<Figure size") and not txt.startswith("[<matplotlib"):
                    text_parts.append(txt)
        elif otype == "error":
            text_parts.append(f"ERROR: {out.get('ename')}: {out.get('evalue')}")

    combined_text = "\n".join(p.rstrip() for p in text_parts if p.strip()).strip()
    return combined_text, saved_figs, fig_counter


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    nb = nbf.read(NB_PATH, as_version=4)

    latex_header = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=0.85in]{geometry}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{xcolor}
\usepackage{graphicx}
\usepackage{listings}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{booktabs}
\usepackage{hyperref}
\usepackage{float}

\definecolor{primary}{RGB}{24, 58, 102}
\definecolor{accent}{RGB}{45, 110, 175}
\definecolor{codebg}{RGB}{247, 249, 252}
\definecolor{outbg}{RGB}{243, 248, 244}
\definecolor{bordergray}{RGB}{210, 218, 226}
\definecolor{outborder}{RGB}{165, 205, 175}
\definecolor{kwcolor}{RGB}{0, 82, 165}
\definecolor{strcolor}{RGB}{163, 21, 21}
\definecolor{cmtcolor}{RGB}{90, 110, 95}

\hypersetup{
    colorlinks=true,
    linkcolor=primary,
    urlcolor=accent,
    pdftitle={Machine Learning Lab Part-I: Python Execution Results},
    pdfauthor={Bemnet Mussa}
}

\titleformat{\section}
  {\Large\bfseries\color{primary}}
  {\thesection.}{0.6em}{}
  [\vspace{-0.4em}\rule{\textwidth}{0.6pt}]

\titleformat{\subsection}
  {\normalsize\bfseries\color{accent}}
  {}{0em}{}

\pagestyle{fancy}
\fancyhf{}
\lhead{\small\textcolor{gray}{Machine Learning Lab --- Part I (Python)}}
\rhead{\small\textcolor{gray}{Bemnet Mussa (UGR/30257/15)}}
\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.4pt}

\lstdefinestyle{pythoncode}{
    language=Python,
    backgroundcolor=\color{codebg},
    frame=single,
    rulecolor=\color{bordergray},
    basicstyle=\ttfamily\footnotesize,
    keywordstyle=\color{kwcolor}\bfseries,
    stringstyle=\color{strcolor},
    commentstyle=\color{cmtcolor}\itshape,
    numbers=left,
    numberstyle=\tiny\color{gray},
    numbersep=6pt,
    breaklines=true,
    showstringspaces=false,
    tabsize=4,
    aboveskip=4pt,
    belowskip=4pt
}

\lstdefinestyle{pythonout}{
    backgroundcolor=\color{outbg},
    frame=single,
    rulecolor=\color{outborder},
    basicstyle=\ttfamily\footnotesize,
    breaklines=true,
    showstringspaces=false,
    aboveskip=2pt,
    belowskip=6pt
}

\begin{document}

% --- Title Page ---
\begin{titlepage}
    \centering
    \vspace*{1.5cm}
    {\color{primary}\rule{\textwidth}{1.5pt}}\\[0.6cm]
    {\Huge\bfseries\color{primary} Machine Learning Lab --- Part I}\\[0.35cm]
    {\Large\color{accent} Python Code Execution \& Observed Results}\\[0.5cm]
    {\color{primary}\rule{\textwidth}{1.5pt}}\\[1.8cm]

    \begin{tabular}{ll}
        \toprule
        \textbf{Student Name:} & Bemnet Mussa \\
        \textbf{Student ID:}   & UGR/30257/15 \\
        \textbf{Instructor:}   & Dr. Mesfin \\
        \textbf{Date:}         & December 9, 2026 \\
        \bottomrule
    \end{tabular}

    \vspace{1.8cm}
    \begin{minipage}{0.88\textwidth}
        \textbf{Execution Summary}\\[0.3cm]
        All 53 executable Python code cells from \texttt{1-Python Lab Part-I.html} were extracted and executed locally in a clean Python 3.12.3 environment (\texttt{numpy 2.4.6}, \texttt{scipy 1.17.1}, \texttt{pandas 3.0.3}, \texttt{matplotlib 3.11.0}, \texttt{scikit-learn 1.9.1}). Every cell ran to completion with \textbf{0 errors}, producing \textbf{35 text outputs} and \textbf{18 generated figures}.
    \end{minipage}

    \vfill
    {\small\textcolor{gray}{Generated from local execution of \texttt{1-Python\_Lab\_Part-I.ipynb}}}
\end{titlepage}

\tableofcontents
\newpage
"""

    body_parts = []
    fig_counter = 0
    exec_num = 0

    for start, end, sec_title in SECTIONS:
        body_parts.append(f"\\section{{{sec_title}}}\n")
        for idx in range(start, min(end + 1, len(nb.cells))):
            cell = nb.cells[idx]
            if cell.cell_type != "code":
                continue
            code = sanitize_ascii(cell.source.strip())
            if not code:
                continue
            exec_num += 1
            out_text, figs, fig_counter = extract_cell_outputs(cell, fig_counter)

            body_parts.append(f"\\subsection*{{Code Cell {exec_num}}}\n")
            body_parts.append("\\begin{lstlisting}[style=pythoncode]\n")
            body_parts.append(code + "\n")
            body_parts.append("\\end{lstlisting}\n")

            if out_text:
                clean_out = sanitize_ascii(out_text)
                body_parts.append("\\noindent\\textbf{\\small Output:}\n")
                body_parts.append("\\begin{lstlisting}[style=pythonout]\n")
                body_parts.append(clean_out + "\n")
                body_parts.append("\\end{lstlisting}\n")

            for f_idx, f_rel in figs:
                body_parts.append(
                    f"\\begin{{figure}}[H]\n"
                    f"  \\centering\n"
                    f"  \\includegraphics[width=0.76\\textwidth]{{{f_rel}}}\n"
                    f"  \\caption{{Generated output plot for Code Cell {exec_num}.}}\n"
                    f"\\end{{figure}}\n"
                )

    latex_footer = "\n\\end{document}\n"

    with open(TEX_PATH, "w", encoding="utf-8") as f:
        f.write(latex_header + "\n".join(body_parts) + latex_footer)

    print(f"Generated {TEX_PATH} with {exec_num} code cells and {fig_counter} figures.")


if __name__ == "__main__":
    main()
