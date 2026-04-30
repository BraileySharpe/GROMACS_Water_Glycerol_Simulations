# Molecular Dynamics Simulation Workflow

### Water–Glycerol System (SPC/E + GAFF2/AM1-BCC)

This guide documents the full workflow for building and running a molecular dynamics simulation of a water–glycerol mixture using GROMACS, starting from environment setup through NPT equilibration.

---

# 0. Environment Setup (Conda)

Create a dedicated environment:

```bash
conda create -n gmx python=3.11 -y
conda activate gmx
```

Install required tools:

```bash
conda install -c conda-forge gromacs openbabel ambertools acpype packmol -y
```

Verify installations:

```bash
gmx --version
obabel -V
antechamber -h
packmol
```

---

# 1. Build Glycerol Molecule (GAFF2 + AM1-BCC)

### 1.1 Generate 3D structure from SMILES

```bash
obabel -:"OCC(O)CO" -O glycerol.pdb --gen3d
```

---

### 1.2 Generate AM1-BCC charges (Antechamber)

```bash
antechamber \
  -i glycerol.pdb -fi pdb \
  -o glycerol.mol2 -fo mol2 \
  -c bcc -s 2
```

---

### 1.3 Generate missing parameters

```bash
parmchk2 -i glycerol.mol2 -f mol2 -o glycerol.frcmod
```

---

### 1.4 Convert to GROMACS format (ACPYPE)

```bash
acpype -i glycerol.mol2 -c bcc
```

Output directory (example):

```text
glycerol.acpype/
```

Key files:

```text
glycerol_GMX.itp
glycerol_GMX.gro
```

---

### 1.5 Split into forcefield + molecule files

You should separate:

* `glycerol_ff.itp` → contains `[ atomtypes ]`
* `glycerol_mol.itp` → contains `[ moleculetype ]`, `[ atoms ]`, etc.

Place into:

```bash
02_topology/
```

---

# 2. Project Structure

```text
systems/
└── spce_gaff2_am1bcc_<system_name>/
    ├── 01_packmol/     # Initial structure generation
    ├── 02_topology/    # Force fields and topology
    ├── 03_em/          # Energy minimization
    ├── 04_nvt/         # NVT equilibration
    ├── 05_npt/         # NPT equilibration
    ├── mdp/            # Simulation parameter files
    └── logs/           # Output logs
```

---

# 3. Topology Setup

Inside `02_topology/`:

```text
glycerol_ff.itp
glycerol_mol.itp
oplsaa.ff/
system.top
```

Example `system.top`:

```ini
#include "glycerol_ff.itp"
#include "oplsaa.ff/forcefield.itp"
#include "glycerol_mol.itp"
#include "oplsaa.ff/spce.itp"

[ system ]
Water–Glycerol Mixture

[ molecules ]
SOL        1000
glycerol   1000
```

---

# 4. Generate Initial Structure (Packmol)

Go to:

```bash
cd 01_packmol
```

### 4.1 Edit `packmol.inp`

```text
tolerance 2.0
filetype pdb
output packed.pdb

structure water_spce.pdb
  number 1000
  inside box 0. 0. 0. 6.0 6.0 6.0
end structure

structure glycerol.pdb
  number 1000
  inside box 0. 0. 0. 6.0 6.0 6.0
end structure
```

---

### 4.2 Run Packmol

```bash
packmol < packmol.inp
```

---

### 4.3 Convert to GROMACS format

```bash
gmx editconf -f packed.pdb -o boxed.gro
```

---

# 5. Energy Minimization (EM)

```bash
cp 01_packmol/boxed.gro 03_em/conf.gro
cp 02_topology/* 03_em/
cp -r 02_topology/oplsaa.ff 03_em/
cp mdp/em.mdp 03_em/
```

Run:

```bash
cd 03_em

gmx grompp -f em.mdp -c conf.gro -p system.top -o em.tpr \
  2>&1 | tee ../logs/grompp_em.log

gmx mdrun -deffnm em \
  2>&1 | tee ../logs/mdrun_em.log
```

Check:

```text
Fmax < 1000
```

---

# 6. NVT Equilibration

```bash
cp 03_em/em.gro 04_nvt/conf.gro
cp 03_em/*itp 04_nvt/
cp 03_em/system.top 04_nvt/
cp -r 03_em/oplsaa.ff 04_nvt/
cp mdp/nvt.mdp 04_nvt/
```

Run:

```bash
cd 04_nvt

gmx grompp -f nvt.mdp -c conf.gro -p system.top -o nvt.tpr \
  2>&1 | tee ../logs/grompp_nvt.log

gmx mdrun -deffnm nvt \
  2>&1 | tee ../logs/mdrun_nvt.log
```

---

# 7. NPT Equilibration

```bash
cp 04_nvt/nvt.gro 05_npt/conf.gro
cp 04_nvt/nvt.cpt 05_npt/
cp 04_nvt/*itp 05_npt/
cp 04_nvt/system.top 05_npt/
cp -r 04_nvt/oplsaa.ff 05_npt/
cp mdp/npt.mdp 05_npt/
```

Run:

```bash
cd 05_npt

gmx grompp -f npt.mdp -c conf.gro -t nvt.cpt -p system.top -o npt.tpr \
  2>&1 | tee ../logs/grompp_npt.log

gmx mdrun -deffnm npt \
  2>&1 | tee ../logs/mdrun_npt.log
```

---

# 8. Production Equilibration

```bash
cp 05_npt/npt.gro 06_production/conf.gro
cp 05_npt/npt.cpt 06_production/
cp 05_npt/*itp 06_production/
cp 05_npt/system.top 06_production/
cp -r 05_npt/oplsaa.ff 06_production/
cp mdp/prod.mdp 06_production/
```

Run:

```bash
cd 06_production

gmx grompp -f prod.mdp -c conf.gro -t npt.cpt -p system.top -o prod.tpr \
  2>&1 | tee ../logs/grompp_npt.log

gmx mdrun -deffnm prod \
  2>&1 | tee ../logs/mdrun_prod.log
```

---

# 9. Analysis

This step can be accomplished at any phase, so long as there is an edr file to read from. Here is an example of generating energy data from a Production phase:

Extract properties:

```bash
gmx energy -f prod.edr -o prod_temp.xvg
gmx energy -f prod.edr -o prod_press.xvg
gmx energy -f prod.edr -o prod_density.xvg
gmx energy -f prod.edr -o prod_volume.xvg
gmx energy -f prod.edr -o prod_etot.xvg
```

---

# Summary

```text
Build Molecule → Pack System → EM → NVT → NPT → Production → Analyze
```

---

# Optional: Run Remotely

Considering these sims can take time to develop, it is recommended to run the code in a process that continues running even after you disconnect from the VM. I personally have been using `tmux` but if you have your own tools for this, that can work as well.

```bash
tmux new -s md
```

Detach:

```text
Ctrl + B → D
```

Reconnect:

```bash
tmux attach -t md
```

---




