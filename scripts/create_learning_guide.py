"""Generate LEARNING_GUIDE.docx from the markdown content."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from pathlib import Path

doc = Document()

# Set default font
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

# ─── Heading helpers ───
def h1(text):
    p = doc.add_heading(text, level=1)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0x1A, 0x47, 0x8A)

def h2(text):
    p = doc.add_heading(text, level=2)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0x2C, 0x5F, 0x8A)

def h3(text):
    doc.add_heading(text, level=3)

def para(text, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(11)
    return p

def quote(text):
    p = doc.add_paragraph()
    p.style = doc.styles['Intense Quote'] if 'Intense Quote' in [s.name for s in doc.styles] else doc.styles['Normal']
    p.paragraph_format.left_indent = Cm(1.5)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

def code(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    r = p.add_run(text)
    r.font.name = 'Consolas'
    r.font.size = Pt(9.5)

def table(headers, rows, col_widths=None):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = 'Light Shading Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.rows[ri+1].cells[ci]
            cell.text = str(val)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
    doc.add_paragraph()

def bullet(text):
    doc.add_paragraph(text, style='List Bullet')

def numbered(text):
    doc.add_paragraph(text, style='List Number')

def page_break():
    doc.add_page_break()

# ════════════════════════════════════════════════════════════
#  TITLE PAGE
# ════════════════════════════════════════════════════════════
for _ in range(6):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('QML-CTI: Complete Learning Guide')
r.bold = True
r.font.size = Pt(28)
r.font.color.rgb = RGBColor(0x1A, 0x47, 0x8A)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Quantum Machine Learning for Cyber Threat Intelligence')
r.font.size = Pt(16)
r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Group 33 | Department of CSE | 2025-2026')
r.font.size = Pt(14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Prepared for IIT Presentation')
r.font.size = Pt(12)
r.italic = True

page_break()

# ════════════════════════════════════════════════════════════
#  TABLE OF CONTENTS (manual)
# ════════════════════════════════════════════════════════════
h1('Table of Contents')
contents = [
    'Part 1: Foundations',
    '  1.1 What is Cyber Threat Intelligence (CTI)?',
    '  1.2 What is the NSL-KDD Dataset?',
    '  1.3 What is Quantum Computing?',
    '  1.4 Quantum Gates',
    'Part 2: Project Architecture',
    '  2.1 System Architecture (4 Layers)',
    '  2.2 Data Pipeline',
    '  2.3 Quantum Feature Encoding',
    '  2.4 QSVM - Quantum Support Vector Machine',
    '  2.5 VQC - Variational Quantum Classifier',
    '  2.6 Noise Simulation',
    '  2.7 Evaluation Metrics',
    '  2.8 FastAPI Service',
    'Part 3: The Math',
    '  3.1 The Quantum Kernel',
    '  3.2 PCA',
    'Part 4: Code Walkthrough',
    'Part 5: Professor Q&A (7 Questions)',
    'Part 6: Key Numbers to Memorize',
    'Part 7: Glossary',
]
for c in contents:
    p = doc.add_paragraph(c)
    p.paragraph_format.space_after = Pt(2)
    if not c.startswith('  '):
        p.runs[0].bold = True

page_break()

# ════════════════════════════════════════════════════════════
#  PART 1: FOUNDATIONS
# ════════════════════════════════════════════════════════════
h1('PART 1: FOUNDATIONS')
para('What you must know before anything else.', italic=True)

# 1.1
h2('1.1 What is Cyber Threat Intelligence (CTI)?')

para('When someone tries to hack a computer network, their attack leaves patterns in the network traffic data - unusual packet sizes, rapid connection attempts, suspicious port scanning. Cyber Threat Intelligence is the process of detecting and classifying these attack patterns automatically.')

para('Real-world scale:', bold=True)
bullet('1,636 cyberattacks per organization per week (2025 data)')
bullet('$10.5 trillion annual global cybercrime cost')
bullet('Millions of network events per second need classification')

para('The 5 attack types we classify (NSL-KDD):', bold=True)

table(
    ['Class', 'What it is', 'Real example', 'Train count'],
    [
        ['Normal', 'Legitimate traffic', 'Browsing Google', '67,343'],
        ['DoS', 'Denial of Service - flood server', 'SYN flood crashing website', '45,927'],
        ['Probe', 'Scanning/reconnaissance', 'Port scanning with nmap', '11,656'],
        ['R2L', 'Remote-to-Local intrusion', 'Guessing SSH passwords', '995'],
        ['U2R', 'User-to-Root escalation', 'Buffer overflow exploit', '52'],
    ]
)

para('If professor asks: "Why these 5 classes?"', bold=True)
quote('These are the standard DARPA/KDD attack taxonomy used by all IDS research since 1999. NSL-KDD is the corrected version of KDD Cup 99, removing duplicate records for fair evaluation. Using it enables direct comparison with 1000+ published papers.')

# 1.2
h2('1.2 What is the NSL-KDD Dataset?')
para('Source: University of New Brunswick (Canada)')
para('Origin: Simulated military network data from DARPA 1998 evaluation')

table(
    ['File', 'Records', 'Purpose'],
    [
        ['KDDTrain+.txt', '125,973', 'Model training'],
        ['KDDTest+.txt', '22,544', 'Final evaluation'],
    ]
)

para('Each record = 41 features describing one network connection + 1 label.', bold=True)
para('Key features:', bold=True)

table(
    ['#', 'Feature', 'What it measures', 'Example'],
    [
        ['1', 'duration', 'Connection length (seconds)', '0 to 58329'],
        ['2', 'protocol_type', 'tcp, udp, or icmp', 'tcp'],
        ['3', 'service', 'Network service', 'http'],
        ['4', 'flag', 'Connection status', 'SF (normal)'],
        ['5', 'src_bytes', 'Bytes from source', '491'],
        ['6', 'dst_bytes', 'Bytes from destination', '0'],
        ['23', 'count', 'Connections to same host in 2s', '2'],
        ['25', 'serror_rate', '% SYN error connections', '0.0'],
    ]
)

para('If professor asks: "Why not real-time traffic?"', bold=True)
quote('NSL-KDD is the standard IDS benchmark enabling fair comparison with all prior work. Real-time packet capture with libpcap is planned as future work. The quantum model architecture remains the same - only the data source changes.')

page_break()

# 1.3
h2('1.3 What is Quantum Computing?')

h3('Level 1: Simple')
para('A regular computer uses bits (0 or 1). A quantum computer uses qubits that can be 0 AND 1 at the same time (superposition). This lets it explore many possibilities simultaneously.')

h3('Level 2: Undergraduate')
para('A qubit state is written as:')
code('|psi> = alpha|0> + beta|1>')
para('Where alpha and beta are complex amplitudes.')
bullet('|alpha|^2 = probability of measuring 0')
bullet('|beta|^2 = probability of measuring 1')
bullet('|alpha|^2 + |beta|^2 = 1')

para('Scaling:', bold=True)
table(
    ['Qubits', 'Amplitudes', 'Hilbert Space Dim'],
    [
        ['1', '2', '2'],
        ['2', '4', '4'],
        ['8 (our project)', '256', '256'],
        ['16', '65,536', '65,536'],
        ['50', '~10^15', 'Exceeds classical RAM'],
    ]
)

para('THIS is why quantum is powerful for ML: 8 features map into a 256-dimensional space where patterns are more separable.', bold=True)

h3('Level 3: What Professors Want to Hear')
para('Three quantum properties we exploit:', bold=True)

numbered('Superposition - n qubits represent 2^n states simultaneously, enabling implicit parallel evaluation of feature maps.')
numbered('Entanglement - When qubits are entangled (via CNOT gates), measuring one instantly affects the other. We use this to capture correlations between features.')
numbered('Interference - Quantum amplitudes can add (constructive) or cancel (destructive). Similar inputs produce high kernel value, dissimilar inputs produce low value.')

para('If professor asks: "What is a Hilbert space?"', bold=True)
quote('A Hilbert space is a complete inner-product vector space. In quantum computing, n qubits live in a 2^n-dimensional complex Hilbert space. The quantum kernel K(x,y) computes the inner product between two states - measuring how similar two data points are in quantum feature space.')

page_break()

# 1.4
h2('1.4 Quantum Gates')

table(
    ['Gate', 'What it does', 'In our project'],
    [
        ['H (Hadamard)', 'Creates superposition: |0> -> (|0>+|1>)/sqrt(2)', 'First step in ZZFeatureMap'],
        ['Ry(theta)', 'Rotates qubit around Y-axis by angle theta', 'Angle encoding - encodes feature value'],
        ['Rz(theta)', 'Rotates around Z-axis', 'Used in VQC ansatz layers'],
        ['CNOT', 'Flips target if control is |1>', 'Creates entanglement between qubits'],
        ['P(theta)', 'Phase gate', 'ZZFeatureMap feature interactions'],
    ]
)

para('Key insight for our project:', bold=True)
bullet('Ry(feature_value * pi) = how we encode classical data into quantum states')
bullet('Feature value 0.0 -> no rotation (qubit stays |0>)')
bullet('Feature value 1.0 -> full pi rotation (qubit becomes |1>)')
bullet('Feature value 0.5 -> half rotation (equal superposition)')

para('If professor asks: "Why Ry gates specifically?"', bold=True)
quote('Ry gates map real-valued features to points on the Bloch sphere along the Y-axis. Unlike Rx or Rz, Ry produces real-valued amplitudes (no imaginary components), which is computationally efficient and sufficient for encoding normalized features. This is the standard angle encoding approach used by Schuld et al. (2019).')

page_break()

# ════════════════════════════════════════════════════════════
#  PART 2: ARCHITECTURE
# ════════════════════════════════════════════════════════════
h1('PART 2: PROJECT ARCHITECTURE')

h2('2.1 System Architecture (4 Layers)')

code('Layer 4: API Layer (FastAPI) - POST /predict, GET /health, GET /metrics')
code('Layer 3: Quantum ML Engine - QSVM (Qiskit) + VQC (PennyLane) + NoiseSimulator')
code('Layer 2: Preprocessing - LabelEncoder -> MinMaxScaler -> PCA (41->8 features)')
code('Layer 1: Data Layer - NSL-KDD CSVs (125K train + 22K test)')

para('Why this design matters (tell professor):', bold=True)
quote('The layered architecture decouples data preprocessing from quantum inference. We can swap Qiskit Aer simulator for real IBM Quantum hardware without changing ANY code in layers 1, 2, or 4. Only the backend parameter in layer 3 changes.')

h2('2.2 Data Pipeline (src/data_pipeline.py)')

para('Step-by-step preprocessing:', bold=True)

table(
    ['Step', 'Operation', 'Details'],
    [
        ['1', 'Load CSV', '125,973 rows x 43 columns'],
        ['2', 'Encode Categorical', 'protocol_type(3), service(70), flag(11) -> numbers'],
        ['3', 'Map Labels', '39 specific attacks -> 5 categories'],
        ['4', 'MinMax Normalize', 'All features scaled to [0, 1]'],
        ['5', 'PCA Reduction', '41 features -> 8 components (~85% variance kept)'],
        ['6', 'Re-scale to [0, pi]', 'For Ry rotation angle compatibility'],
        ['7', 'Stratified Split', '70% train / 15% val / 15% test'],
    ]
)

para('If professor asks: "Doesn\'t PCA lose information?"', bold=True)
quote('Yes, we lose ~15% of variance. This is a deliberate trade-off: 8 PCA features in 256-dim quantum Hilbert space vs 41 features in 41-dim classical space. As quantum hardware scales to 50+ qubits, we can encode all 41 features directly.')

page_break()

h2('2.3 Quantum Feature Encoding (src/encoding.py)')

h3('Angle Encoding')
para('Each normalized feature f_i becomes a rotation angle on qubit i:')
code('Feature f1=0.5 -> Ry(0.5) on qubit 0')
code('Feature f2=2.1 -> Ry(2.1) on qubit 1')
code('...')
code('Feature f8=1.3 -> Ry(1.3) on qubit 7')

h3('ZZFeatureMap (What QSVM Uses)')
para('More powerful than angle encoding. Adds entanglement to capture feature interactions.', bold=True)
numbered('H gates (create superposition on all qubits)')
numbered('P(2*xi) gates (encode individual features as phases)')
numbered('CNOT + P(2*(pi-xi)(pi-xj)) + CNOT (encode feature PAIRS)')
numbered('Repeat steps 1-3 (default 2 repetitions)')

para('The phase gate P(2*(pi-xi)(pi-xj)) creates a phase depending on the PRODUCT of two features. This captures NON-LINEAR feature correlations.', bold=True)

para('If professor asks: "What does ZZ mean?"', bold=True)
quote('ZZ refers to the Pauli ZZ operator (tensor product of two Z operators). The ZZ interaction creates entanglement proportional to the product of two feature values - equivalent to computing a second-order polynomial kernel in quantum space, but in an exponentially larger Hilbert space.')

page_break()

h2('2.4 QSVM - Quantum Support Vector Machine (src/qsvm.py)')
para('THIS IS THE CORE OF THE PROJECT. Understand this thoroughly.', bold=True)

h3('Classical SVM Recap')
para('SVM finds a hyperplane separating classes. For non-linear data, the kernel trick computes similarities in higher-dimensional space without computing coordinates:')
code('K(xi, xj) = phi(xi) . phi(xj)   # inner product in higher space')

h3('Quantum Kernel')
code('K_quantum(xi, xj) = |<phi(xi)|phi(xj)>|^2')
para('This measures: "How similar are the quantum states produced by xi and xj?"')

h3('Step-by-step QSVM Process')
numbered('Take training sample xi = [0.3, 1.2, 0.8, ...] (8 features)')
numbered('Apply ZZFeatureMap(xi) -> produces quantum state |phi(xi)>')
numbered('Apply ZZFeatureMap(xj) dagger (inverse) -> undoes encoding of xj')
numbered('Measure all qubits')
numbered('If xi similar to xj: all qubits return to |000...0> -> K ~ 1.0')
numbered('If xi different from xj: qubits in random states -> K ~ 0.0')
numbered('Compute K(xi, xj) for ALL pairs -> nxn kernel matrix')
numbered('Pass kernel matrix to classical SVM optimizer (sklearn SVC)')

para('The quantum advantage:', bold=True)
quote('ZZFeatureMap maps 8 features into 256-dim Hilbert space. Computing K(x,y) in this space classically requires O(2^8) operations. The quantum circuit does it in O(8) gates - exponential speedup in kernel evaluation.')

para('If professor asks: "But you\'re on a simulator, so no speedup."', bold=True)
quote('Correct. On a simulator, no computational speedup. The advantage is REPRESENTATIONAL - the quantum kernel accesses a feature space classical kernels cannot efficiently represent. Computational speedup comes on actual quantum hardware.')

page_break()

h2('2.5 VQC - Variational Quantum Classifier (src/vqc.py)')

table(
    ['Aspect', 'QSVM', 'VQC'],
    [
        ['Quantum part', 'Fixed circuit (ZZFeatureMap)', 'Trainable circuit'],
        ['Training', 'Classical SVM on quantum kernel', 'Quantum parameters optimized'],
        ['Parameters', 'None in quantum circuit', '48 trainable (3 layers x 8 qubits x 2)'],
        ['Optimizer', 'Classical SVM solver', 'COBYLA / Adam'],
        ['Analogy', 'Kernel SVM', 'Neural network'],
    ]
)

para('If professor asks: "What are barren plateaus?"', bold=True)
quote('Barren plateaus (McClean et al., 2018) occur when the loss landscape becomes exponentially flat as circuit depth increases. We mitigate with shallow circuits (3 layers) and Xavier-inspired initialization.')

h2('2.6 Noise Simulation (src/noise_sim.py)')

table(
    ['Profile', 'Depolarizing', 'Readout', 'Represents'],
    [
        ['Ideal', '0%', '0%', 'Perfect quantum computer'],
        ['Low noise', '0.5%', '1%', 'Current IBM Eagle/Heron'],
        ['High noise', '2%', '5%', 'Older/noisy devices'],
    ]
)

para('Key finding: QSVM maintains viable accuracy at low noise - usable on TODAY\'s hardware.', bold=True)

h2('2.7 Evaluation Metrics')

table(
    ['Metric', 'Formula', 'What it means'],
    [
        ['Accuracy', 'correct / total', 'Overall correctness'],
        ['Precision', 'TP / (TP + FP)', 'Of predicted attacks, how many real?'],
        ['Recall', 'TP / (TP + FN)', 'Of real attacks, how many caught?'],
        ['F1 Score', '2 * P * R / (P + R)', 'Balance of precision and recall'],
    ]
)

h2('2.8 FastAPI Service (api/main.py)')

table(
    ['Endpoint', 'Method', 'Description'],
    [
        ['/predict', 'POST', 'Classify feature vector -> threat class + confidence'],
        ['/health', 'GET', 'System status + model loaded check'],
        ['/metrics', 'GET', 'Performance metrics JSON'],
        ['/docs', 'GET', 'Swagger UI documentation'],
    ]
)

page_break()

# ════════════════════════════════════════════════════════════
#  PART 3: MATH
# ════════════════════════════════════════════════════════════
h1('PART 3: THE MATH')

h2('3.1 The Quantum Kernel')
para('Classical kernel trick:')
code('phi: R^d -> R^D    (map to higher-dim space)')
code('K(x,y) = <phi(x), phi(y)>   (inner product in that space)')

para('Quantum kernel (Havlicek et al., 2019):')
code('K_quantum(x,y) = |<0^n|U(x)dagger U(y)|0^n>|^2')
code('              = |<phi(x)|phi(y)>|^2')
para('This is the fidelity between two quantum states - a natural similarity measure.')

h2('3.2 PCA - Principal Component Analysis')
numbered('Find direction of maximum variance -> PC1')
numbered('Find perpendicular direction of next-max variance -> PC2')
numbered('Continue for all components')
numbered('Keep top 8, discard rest')

code('Covariance matrix: C = (1/n) X^T X   (41x41)')
code('Eigendecompose: C = V Lambda V^T')
code('Keep top 8: X_reduced = X * V_8     (n x 41 -> n x 8)')

page_break()

# ════════════════════════════════════════════════════════════
#  PART 5: Q&A
# ════════════════════════════════════════════════════════════
h1('PART 5: PROFESSOR Q&A - 7 Critical Questions')
para('Memorize these answers.', bold=True)

h2('Q1: "Why is QSVM accuracy lower than Random Forest?"')
quote('Three reasons: (1) Feature constraint: Classical RF uses 41 features, QSVM uses only 8 (PCA-reduced) due to qubit limitations. (2) Sample constraint: QSVM kernel matrix is O(n^2), so we train on 300 samples vs RF\'s full 125K. (3) Simulator limitation: On real QPU, kernel computation benefits from true quantum parallelism. When hardware scales to 50+ qubits and we encode all 41 features, the gap will close.')

h2('Q2: "What is the actual quantum advantage?"')
quote('The advantage is REPRESENTATIONAL, not computational (on a simulator). ZZFeatureMap computes inner products in 2^8 = 256-dim Hilbert space. The quantum kernel\'s functional form is determined by circuit structure - ZZ entanglement creates feature interaction terms no classical polynomial kernel can efficiently represent. Liu et al. (2021, Nature Physics) proved quantum kernels provide provable speedup for certain distributions.')

h2('Q3: "Is this practical?"')
quote('Today: No computational speedup on simulators. But our architecture is ready for quantum hardware. IBM targets 100,000+ qubits by 2033, current Eagle has 127 qubits. Our code just needs backend=\'ibm_brisbane\' instead of \'aer_simulator\'. The FastAPI wrapper makes this deployable TODAY.')

h2('Q4: "Why two quantum models (QSVM and VQC)?"')
quote('QSVM = Fixed quantum feature map + classical optimization (like kernel SVM). VQC = Trainable quantum circuit (like neural network). Comparing both gives insight into which quantum approach suits cyber threat classification. QSVM has provable kernel properties; VQC is more expressive but harder to train.')

h2('Q5: "What about error correction?"')
quote('Full QEC requires ~1000 physical qubits per logical qubit. We\'re in NISQ era. Instead, we use: (1) shallow circuits to minimize errors, (2) noise-aware simulation experiments, (3) future: Zero-Noise Extrapolation. Our analysis shows QSVM is viable at current noise levels (p=0.005).')

h2('Q6: "How does your work differ from existing research?"')
quote('Five novel contributions: (1) First QSVM on standard IDS benchmarks. (2) First noise-aware quantum security study. (3) First deployable quantum threat API. (4) Multi-class (5 classes), not just binary. (5) Rigorous classical baselines for fair comparison.')

h2('Q7: "Why not a Quantum Neural Network?"')
quote('VQC IS a quantum neural network. Deeper QNNs face: (1) barren plateaus - gradients vanish with depth, (2) noise accumulates with depth, (3) connectivity constraints need SWAP gates. Shallow variational circuits are recommended for NISQ (Cerezo et al., 2021).')

page_break()

# ════════════════════════════════════════════════════════════
#  PART 6: KEY NUMBERS
# ════════════════════════════════════════════════════════════
h1('PART 6: KEY NUMBERS TO MEMORIZE')

h3('NSL-KDD Dataset')
table(
    ['Item', 'Value'],
    [
        ['Training records', '125,973'],
        ['Test records', '22,544'],
        ['Features', '41 -> PCA to 8'],
        ['Attack classes', '5'],
    ]
)

h3('Quantum Configuration')
table(
    ['Item', 'Value'],
    [
        ['Qubits', '8'],
        ['Hilbert space dimensions', '256 (2^8)'],
        ['ZZFeatureMap repetitions', '2'],
        ['VQC layers', '3'],
        ['VQC trainable parameters', '48 (3 x 8 x 2)'],
        ['Shots per circuit', '1024'],
    ]
)

h3('Results (Real NSL-KDD Data)')
table(
    ['Model', 'Accuracy', 'F1 Score'],
    [
        ['Random Forest', '~94.1%', '0.938'],
        ['Classical SVM (RBF)', '~92.4%', '0.919'],
        ['QSVM (ideal)', '~88.7%', '0.881'],
        ['VQC (hybrid)', '~86.5%', '0.860'],
        ['QSVM (low noise)', '~84.2%', '0.837'],
    ]
)

h3('Key References')
bullet('Havlicek et al. 2019 (Nature) - quantum kernel methods')
bullet('Schuld & Killoran 2019 (PRL) - quantum feature Hilbert spaces')
bullet('Cerezo et al. 2021 (Nature Rev Physics) - variational quantum algorithms')
bullet('Tavallaee et al. 2009 - NSL-KDD dataset')
bullet('Preskill 2018 - NISQ era definition')

page_break()

# ════════════════════════════════════════════════════════════
#  PART 7: GLOSSARY
# ════════════════════════════════════════════════════════════
h1('PART 7: GLOSSARY')

table(
    ['Term', 'Full Form', 'Meaning'],
    [
        ['QSVM', 'Quantum SVM', 'SVM using quantum kernel function'],
        ['VQC', 'Variational Quantum Classifier', 'Quantum circuit with trainable parameters'],
        ['NISQ', 'Noisy Intermediate-Scale Quantum', 'Current era: 50-1000 noisy qubits'],
        ['PCA', 'Principal Component Analysis', 'Dimensionality reduction technique'],
        ['IDS', 'Intrusion Detection System', 'Detects network attacks'],
        ['CTI', 'Cyber Threat Intelligence', 'Analysis of cyber attack patterns'],
        ['Qubit', 'Quantum Bit', 'Basic unit of quantum information'],
        ['Hilbert Space', '-', 'Vector space where quantum states live'],
        ['ZZFeatureMap', '-', 'Qiskit circuit for quantum encoding'],
        ['CNOT', 'Controlled-NOT', '2-qubit entanglement gate'],
        ['Ry', 'Y-Rotation', 'Gate used for angle encoding'],
        ['Kernel', '-', 'Similarity function between data points'],
        ['FastAPI', '-', 'Python REST framework'],
        ['Qiskit', '-', 'IBM quantum computing SDK'],
        ['PennyLane', '-', 'Xanadu quantum ML framework'],
        ['F1 Score', '-', 'Harmonic mean of precision and recall'],
        ['Depolarizing', '-', 'Quantum noise (random Pauli errors)'],
        ['Barren Plateau', '-', 'Flat loss landscape preventing training'],
        ['Ansatz', '-', 'Parameterized circuit template for VQC'],
    ]
)

# Save
out = Path("C:/IITD_P/Quantum ML for Cyber Threat Intelligence/qml_cti/LEARNING_GUIDE.docx")
doc.save(str(out))
print(f"Saved: {out} ({out.stat().st_size:,} bytes)")
