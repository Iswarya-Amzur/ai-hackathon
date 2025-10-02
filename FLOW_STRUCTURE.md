# 🏗️ **Hackathon in a Box - Complete Flow Structure**

## 📊 **System Architecture Overview**

```
┌─────────────────────────────────────────────────────────────────┐
│                    HACKATHON IN A BOX                           │
│                                                                 │
│  Input: Challenge Description                                   │
│  Output: Complete Hackathon Project                            │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 **Main Workflow (CORRECTED ORDER)**

### **Entry Point**
```
User Input: "Build a simple todo app"
           ↓
    Creates HackathonState
           ↓
    Starts LangGraph Workflow
```

### **Agent Execution Sequence (FIXED)**
```
1. RESEARCHER  →  2. DESIGNER  →  3. DEVELOPER  →  4. PM  →  5. PRESENTER  →  6. REDTEAM
   ├─ Research    ├─ Wireframes   ├─ Code Gen    ├─ Specs  ├─ Pitch Deck   ├─ Review
   ├─ Market      ├─ UI/UX        ├─ Repository  ├─ Tasks  ├─ Demo         ├─ Security
   └─ Personas    └─ Design Sys   └─ Deploy      └─ Jira   └─ Materials    └─ Quality
```

---

## 🎯 **Detailed Agent Responsibilities**

### **1. 🔍 RESEARCHER AGENT**
**Purpose:** Market research and requirement analysis
```python
# File: app/agents/researcher.py
# Execution: researcher.run(state)
```

**Responsibilities:**
- 📊 Market analysis and sizing
- 🏢 Competitor research  
- 👥 User persona development
- 📋 Technical requirement definition
- 💼 Business opportunity assessment

**Input:** `state.challenge`
**Output:** `state.research` (market data, personas, requirements)

---

### **2. 🎨 DESIGNER AGENT** ✅ **RUNS BEFORE DEV (FIXED)**
**Purpose:** UI/UX design and wireframe creation
```python
# File: app/agents/designer.py
# Execution: designer.run(state)
```

**Responsibilities:**
- 🖼️ User experience design
- 🎯 User interface design
- 📐 **Wireframe creation** (KEY!)
- 🖥️ Mockup generation
- 🎨 Design system definition
- ♿ Accessibility considerations

**Input:** `state.challenge` + `state.research`
**Output:** `state.design_assets[]` (wireframe HTML files)

**Critical Files Created:**
```
outputs/design/{project}-wireframe.html  ← Used by Developer!
outputs/design/{project}-wireframe.png
```

---

### **3. 💻 DEVELOPER AGENT** ✅ **NOW USES WIREFRAMES**
**Purpose:** Code generation and repository creation
```python
# File: app/agents/dev.py
# Execution: dev.run(state)
```

**Responsibilities:**
- 🏗️ Software architecture design
- 📝 Code structure and scaffolding
- 🔗 API design and implementation
- 🗄️ Database schema design
- 🚀 Deployment configuration
- 🧪 Testing strategy

**Input:** `state.challenge` + `state.research` + **`state.design_assets`** ✅
**Output:** `state.repo_url` + `state.code_paths[]`

**Key Process:**
```python
# Lines 111-120 in dev.py
if state.design_assets:
    wireframe_path = state.design_assets[0]  # Get wireframe
    with open(wireframe_path, 'r') as f:
        wireframe_content = f.read()         # Read HTML/CSS
    context += f"WIREFRAME TO IMPLEMENT:\n{wireframe_content}"  # Send to LLM
```

---

### **4. 📋 PM (Product Manager) AGENT**
**Purpose:** Product strategy and project management
```python
# File: app/agents/pm.py
# Execution: pm.run(state)
```

**Responsibilities:**
- 📊 Product vision and strategy
- 🎯 Feature prioritization
- 🗺️ Product roadmap creation
- 📈 Success metrics definition
- 👥 Stakeholder requirement analysis
- ⚠️ Risk assessment and mitigation

**Input:** All previous state data
**Output:** `state.spec_md_path` + `state.jira_tasks[]`

---

### **5. 🎤 PRESENTER AGENT**
**Purpose:** Presentation materials and demo content
```python
# File: app/agents/presenter.py
# Execution: presenter.run(state)
```

**Responsibilities:**
- 📊 Pitch deck creation
- 📝 Demo script writing
- 🖼️ Presentation slide design
- 📄 Executive summary creation
- 🎥 Demo video planning
- 💼 Investor presentation materials

**Input:** Complete project state
**Output:** `state.slides_path` (PowerPoint presentations)

---

### **6. 🔒 REDTEAM AGENT**
**Purpose:** Security assessment and quality review
```python
# File: app/agents/redteam.py
# Execution: redteam.run(state)
```

**Responsibilities:**
- 🛡️ Security vulnerability assessment
- 🔍 Code quality analysis
- ⚠️ Business risk evaluation
- ✅ Compliance checking
- 🕵️ Penetration testing planning
- 🛠️ Risk mitigation recommendations

**Input:** All project artifacts
**Output:** Security and quality reports

---

## 🔄 **State Management Flow**

### **HackathonState Object**
```python
# File: app/state.py
class HackathonState:
    challenge: str                    # Input challenge
    research: Optional[str]           # From Researcher
    design_assets: List[str]          # From Designer (wireframes!)
    repo_url: Optional[str]           # From Developer
    code_paths: List[str]             # From Developer
    spec_md_path: Optional[str]       # From PM
    slides_path: Optional[str]        # From Presenter
    approvals: Dict[str, bool]        # Agent approvals
    iteration: int                    # Workflow iteration
```

### **Data Flow Between Agents**
```
Researcher → research → Designer → design_assets → Developer → repo_url
                           ↓                           ↓
                    wireframes.html              functional_app/
                    (design specs)               (matching design)
```

---

## 🎯 **Key Fix Implementation**

### **Before (BROKEN WORKFLOW):**
```python
# In app/graph.py (OLD)
workflow.add_edge("researcher", "dev")      # Dev ran 2nd ❌
workflow.add_edge("dev", "designer")        # Designer ran 3rd ❌
```
**Problem:** Developer had no wireframes to work with!

### **After (FIXED WORKFLOW):**
```python
# In app/graph.py (NEW)
workflow.add_edge("researcher", "designer") # Designer runs 2nd ✅
workflow.add_edge("designer", "dev")        # Dev runs 3rd ✅
```
**Solution:** Developer now receives wireframes and generates matching code!

---

## 🚀 **Complete Execution Flow**

### **1. Initialization**
```bash
python -m app.main --challenge "Build a simple todo app"
```

### **2. LangGraph Execution**
```
graph.compile().invoke(initial_state)
```

### **3. Sequential Agent Calls**
```
researcher_node(state) → designer_node(state) → dev_node(state) → pm_node(state) → presenter_node(state) → redteam_node(state)
```

### **4. Iteration Control**
```python
# Max 2 iterations with approval system
if state.approved() or state.iteration >= MAX_ITERS:
    return "stop"
else:
    return "loop"  # Go back to researcher
```

### **5. Final Output**
```
📁 Generated Repository (GitHub)
📊 Product Specifications 
🎨 Design Assets (Wireframes)
📈 Pitch Deck (PowerPoint)
📋 Project Summary
```

---

## 🔍 **Workflow Verification**

### **Execution Order Test**
```python
# The corrected workflow ensures:
1. Designer creates wireframes FIRST
2. Developer reads wireframes from state.design_assets[0]
3. LLM gets full wireframe HTML/CSS context
4. Generated code matches wireframe design exactly
```

### **Expected Results**
- ✅ Weather apps look like weather interfaces
- ✅ Todo apps have proper task management layouts  
- ✅ All apps match their wireframe designs
- ❌ No more generic "Welcome to Your Project" templates

The workflow architecture has been successfully corrected! 🎉