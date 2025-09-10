import streamlit as st

def insert_content_with_refresh(content):
    """Helper function to insert content and force editor refresh"""
    # Determine which editor to insert into based on page context
    if 'template_content' in st.session_state:
        st.session_state.template_content += content
        # Force template editor refresh if counter exists
        if 'template_update_counter' in st.session_state:
            st.session_state.template_update_counter += 1
    elif 'editor_content' in st.session_state:
        st.session_state.editor_content += content
        # Force main editor refresh if counter exists
        if 'editor_update_counter' in st.session_state:
            st.session_state.editor_update_counter += 1
    else:
        # Initialize editor_content if neither exists
        st.session_state.editor_content = content

def render_markdown_help():
    """Common markdown help component for both Templates and Question Paper pages"""
    
    # Enhanced Markdown Help Section
    st.markdown("**📚 Markdown Quick Help**")
    
    # Enhanced formatting guide with better organization
    with st.expander("📖 Formatting Guide", expanded=False):
        st.markdown("""
        <div class="help-section">
        <h4>🎨 Basic Formatting:</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.code("""# Large Heading
## Medium Heading  
### Small Heading

**Bold text**
*Italic text*
***Bold and Italic***

- Bullet point 1
- Bullet point 2

1. Numbered item 1
2. Numbered item 2

> Blockquote text

`Inline code`

Subscript: H~2~O
Superscript: X^2^
Highlight: ==very important words==
Strikethrough: ~~The world is flat.~~
Image: ![alt text](image.jpg)""")
        
        st.markdown("**Text Alignment:**")
        st.code("""Left aligned (default)
<div align="center">Center aligned text</div>
<div align="right">Right aligned text</div>""")
        
        st.markdown("""
        <div class="help-section">
        <h4>📝 Question Paper Specific:</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.code("""## Section A: Multiple Choice (20 marks)

**Q1.** What is the capital of France?
- a) London
- b) Berlin
- c) Paris ✓
- d) Madrid

**Q2.** Choose the correct option:
   i) Option 1
  ii) Option 2
 iii) Option 3

## Section B: Short Answer (30 marks)

**Q1. (5 marks)** Explain photosynthesis.

**Answer Space:** 
_________________________________
_________________________________

## Section C: Essay Questions (50 marks)

**Q1. (10 marks)** Write an essay on...

**Marking Scheme:**
- Introduction (2 marks)
- Main content (6 marks)  
- Conclusion (2 marks)""")

    # Enhanced Quick Insert with detailed previews
    st.markdown("**⚡ Quick Insert Templates**")
    
    # MCQ Template
    with st.expander("📝 Multiple Choice Question", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
**Q[X].** [Your question here]<br>
- a) [Option A]<br>
- b) [Option B]<br>
- c) [Option C]<br>
- d) [Option D]
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert MCQ Template", use_container_width=True, key="add_mcq"):
            mcq_template = """
**Q[X].** [Your question here]
- a) [Option A]
- b) [Option B] 
- c) [Option C]
- d) [Option D]

"""
            insert_content_with_refresh(mcq_template)
            st.rerun()
    
    # Short Answer Template
    with st.expander("📋 Short Answer Question", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
**Q[X]. ([X] marks)** [Your question here]<br><br>
**Answer Space:**<br>
_________________________________<br>
_________________________________
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert Short Answer", use_container_width=True, key="add_short"):
            short_template = """
**Q[X]. ([X] marks)** [Your question here]

**Answer Space:**
_________________________________
_________________________________

"""
            insert_content_with_refresh(short_template)
            st.rerun()
    
    # Essay Question Template
    with st.expander("📄 Essay Question", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
**Q[X]. ([X] marks)** [Your essay question here]<br><br>
**Marking Scheme:**<br>
- Point 1 ([X] marks)<br>
- Point 2 ([X] marks)<br>
- Point 3 ([X] marks)
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert Essay Question", use_container_width=True, key="add_essay"):
            essay_template = """
**Q[X]. ([X] marks)** [Your essay question here]

**Marking Scheme:**
- Point 1 ([X] marks)
- Point 2 ([X] marks)
- Point 3 ([X] marks)

"""
            insert_content_with_refresh(essay_template)
            st.rerun()
    
    # Table Template
    with st.expander("📊 Table", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
| Column 1 | Column 2 | Column 3 |<br>
|----------|----------|----------|<br>
| Data 1   | Data 2   | Data 3   |<br>
| Data 4   | Data 5   | Data 6   |
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert Table", use_container_width=True, key="add_table"):
            table_template = """
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Data 1   | Data 2   | Data 3   |
| Data 4   | Data 5   | Data 6   |

"""
            insert_content_with_refresh(table_template)
            st.rerun()
    
    # Section Header Template
    with st.expander("🏷️ Section Header", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
## Section [X]: [Section Name] ([X] marks)<br>
**Instructions:** [Section-specific instructions]<br>
---
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert Section", use_container_width=True, key="add_section"):
            section_template = """
## Section [X]: [Section Name] ([X] marks)
**Instructions:** [Section-specific instructions]

---

"""
            insert_content_with_refresh(section_template)
            st.rerun()
    
    # Math Formula Template
    with st.expander("🧮 Math Formula", expanded=False):
        st.markdown("**Preview:**")
        st.markdown("""
        <div class="insert-preview">
**Formula:** $E = mc^2$<br><br>
**Solve for x:** $2x + 5 = 15$<br><br>
**Equation:** $\\frac{a}{b} = \\frac{c}{d}$
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ Insert Math Formula", use_container_width=True, key="add_math"):
            math_template = """
**Formula:** $[Your formula here]$

**Solve:** $[Your equation here]$

"""
            insert_content_with_refresh(math_template)
            st.rerun()
    
    # Markdown Table Creator
    with st.expander("📊 Markdown Table Creator", expanded=False):
        st.markdown("**Create Custom Tables:**")
        
        # Table dimensions
        table_col1, table_col2 = st.columns(2)
        with table_col1:
            table_rows = st.number_input("Rows:", min_value=2, max_value=10, value=3, key="common_table_rows")
        with table_col2:
            table_cols = st.number_input("Columns:", min_value=2, max_value=8, value=3, key="common_table_cols")
        
        # Table alignment
        alignment_options = ["Left", "Center", "Right"]
        table_alignment = st.selectbox("Alignment:", alignment_options, key="common_table_align")
        
        # Generate table preview
        if st.button("📋 Generate Table", use_container_width=True, key="common_generate_table"):
            # Create alignment syntax
            align_syntax = {
                "Left": ":---",
                "Center": ":---:",
                "Right": "---:"
            }[table_alignment]
            
            # Generate table headers
            headers = []
            separators = []
            for col in range(table_cols):
                headers.append(f"Header {col + 1}")
                separators.append(align_syntax)
            
            # Generate table rows
            table_lines = []
            table_lines.append("| " + " | ".join(headers) + " |")
            table_lines.append("| " + " | ".join(separators) + " |")
            
            for row in range(table_rows - 1):  # -1 because header is already added
                row_data = []
                for col in range(table_cols):
                    row_data.append(f"Row {row + 1} Col {col + 1}")
                table_lines.append("| " + " | ".join(row_data) + " |")
            
            table_markdown = "\n".join(table_lines) + "\n\n"
            
            # Store in session state for preview
            st.session_state.common_generated_table = table_markdown
            
            # Show markdown preview
            st.markdown("**Markdown Preview:**")
            st.code(table_markdown, language="markdown")
            
            # Show rendered preview
            st.markdown("**Rendered Preview:**")
            st.markdown(table_markdown)
            
        # Insert generated table
        if 'common_generated_table' in st.session_state:
            if st.button("➕ Insert Table", use_container_width=True, key="common_insert_generated_table"):
                insert_content_with_refresh(st.session_state.common_generated_table)
                st.success("✅ Table inserted into editor!")
                st.rerun()
    
    # Advanced Table Templates with Preview
    with st.expander("📋 Table Templates", expanded=False):
        st.markdown("**Quick Table Templates:**")
        
        # Initialize table template selection in session state
        if 'selected_table_template' not in st.session_state:
            st.session_state.selected_table_template = None
        
        template_col1, template_col2 = st.columns(2)
        
        with template_col1:
            # Grade/Marks table
            if st.button("📊 Grade Table", use_container_width=True, key="common_grade_table"):
                grade_table = """| Student Name | Subject | Marks | Grade |
|:-------------|:--------|:-----:|:-----:|
| Student 1    | Math    | 85    | A     |
| Student 2    | Math    | 78    | B+    |
| Student 3    | Math    | 92    | A+    |
"""
                insert_content_with_refresh(grade_table + "\n\n")
                # Set selected template for preview
                st.session_state.selected_table_template = "grade"
                st.rerun()
            
            # Marking Scheme table
            if st.button("✏️ Marking Scheme", use_container_width=True, key="common_marking_table"):
                marking_table = """| Question | Marks | Criteria |
|:---------|:-----:|:---------|
| Q1       | 5     | Complete answer with explanation |
| Q2       | 3     | Correct formula and calculation |
| Q3       | 7     | Analysis with examples |
| Q4       | 10    | Essay format with conclusion |
"""
                insert_content_with_refresh(marking_table + "\n\n")
                # Set selected template for preview
                st.session_state.selected_table_template = "marking"
                st.rerun()
        
        with template_col2:
            # Time Allocation table
            if st.button("⏰ Time Allocation", use_container_width=True, key="common_time_table"):
                time_table = """| Section | Questions | Time | Marks |
|:--------|:---------:|:----:|:-----:|
| A       | 1-10      | 30 min | 20    |
| B       | 11-15     | 45 min | 30    |
| C       | 16-18     | 45 min | 50    |
| **Total** | **18** | **2 hrs** | **100** |
"""
                insert_content_with_refresh(time_table + "\n\n")
                # Set selected template for preview
                st.session_state.selected_table_template = "time"
                st.rerun()
            
            # Subject Topics table
            if st.button("📚 Topics Coverage", use_container_width=True, key="common_topics_table"):
                topics_table = """| Unit | Topic | Weightage | Question Types |
|:-----|:------|:---------:|:---------------|
| 1    | Introduction | 20% | MCQ, Short Answer |
| 2    | Core Concepts | 40% | Long Answer, Problems |
| 3    | Applications | 30% | Case Studies, Analysis |
| 4    | Review | 10% | MCQ, Quick Questions |
"""
                insert_content_with_refresh(topics_table + "\n\n")
                # Set selected template for preview
                st.session_state.selected_table_template = "topics"
                st.rerun()
        
        # Show preview for selected template only
        if st.session_state.selected_table_template:
            st.markdown("---")
            st.markdown("**Preview:**")
            
            if st.session_state.selected_table_template == "grade":
                grade_table_preview = """| Student Name | Subject | Marks | Grade |
|:-------------|:--------|:-----:|:-----:|
| Student 1    | Math    | 85    | A     |
| Student 2    | Math    | 78    | B+    |
| Student 3    | Math    | 92    | A+    |"""
                st.markdown(grade_table_preview)
            
            elif st.session_state.selected_table_template == "marking":
                marking_table_preview = """| Question | Marks | Criteria |
|:---------|:-----:|:---------|
| Q1       | 5     | Complete answer with explanation |
| Q2       | 3     | Correct formula and calculation |
| Q3       | 7     | Analysis with examples |
| Q4       | 10    | Essay format with conclusion |"""
                st.markdown(marking_table_preview)
            
            elif st.session_state.selected_table_template == "time":
                time_table_preview = """| Section | Questions | Time | Marks |
|:--------|:---------:|:----:|:-----:|
| A       | 1-10      | 30 min | 20    |
| B       | 11-15     | 45 min | 30    |
| C       | 16-18     | 45 min | 50    |
| **Total** | **18** | **2 hrs** | **100** |"""
                st.markdown(time_table_preview)
            
            elif st.session_state.selected_table_template == "topics":
                topics_table_preview = """| Unit | Topic | Weightage | Question Types |
|:-----|:------|:---------:|:---------------|
| 1    | Introduction | 20% | MCQ, Short Answer |
| 2    | Core Concepts | 40% | Long Answer, Problems |
| 3    | Applications | 30% | Case Studies, Analysis |
| 4    | Review | 10% | MCQ, Quick Questions |"""
                st.markdown(topics_table_preview)