"""
fix_dashboard.py – Replaces all remaining Firestore references in admin_dashboard.html
with localStorage equivalents.
"""

import re

FILE = 'attendance-app-main/admin_dashboard.html'

with open(FILE, 'r', encoding='utf-8') as f:
    content = f.read()

changes = 0

# ──────────────────────────────────────────────────────────────────────────────
# Helper: report success/failure of a replacement
# ──────────────────────────────────────────────────────────────────────────────
def replace_once(old, new, label):
    global content, changes
    if old in content:
        content = content.replace(old, new, 1)
        print(f'  [OK] {label}')
        changes += 1
    else:
        print(f'  [MISS] {label} - NOT FOUND (skipped)')

# ──────────────────────────────────────────────────────────────────────────────
# 1. updateTeacherSubjects – still has Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""      // Update teacher subjects
      window.updateTeacherSubjects = async function() {
        const subjectsInput = document.getElementById("teacherSubjects").value;
        const subjects = subjectsInput.split(',').map(s => s.trim()).filter(s => s.length > 0);
        
        try {
          const teacherRef = doc(db, "teachers", currentUser.uid);
          await updateDoc(teacherRef, {
            subjects: subjects
          });
          
          teacherData.subjects = subjects;
          populateSubjectDropdowns();
          
          const modal = bootstrap.Modal.getInstance(document.getElementById("manageSubjectsModal"));
          modal.hide();
          
          alert("Subjects updated successfully!");
        } catch (error) {
          console.error("Error updating subjects:", error);
          alert("Error updating subjects. Please try again.");
        }
      };""",
    new=r"""      // Update teacher subjects
      window.updateTeacherSubjects = function() {
        const subjectsInput = document.getElementById("teacherSubjects").value;
        const subjects = subjectsInput.split(',').map(s => s.trim()).filter(s => s.length > 0);
        teacherData.subjects = subjects;
        lsSaveTeacher(currentUser.email, teacherData);
        populateSubjectDropdowns();
        const modal = bootstrap.Modal.getInstance(document.getElementById("manageSubjectsModal"));
        if (modal) modal.hide();
        Swal.fire({ icon:'success', title:'Subjects Updated', text:'Teaching subjects saved.', timer:1500, showConfirmButton:false });
      };""",
    label='updateTeacherSubjects'
)

# ──────────────────────────────────────────────────────────────────────────────
# 2. Batch exam marks save (writeBatch block)
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Save marks to Firestore
          const batch = writeBatch(db);
          
          marksToSave.forEach(({ studentId, mark, obtainedMarks }) => {
            const studentRef = doc(db, "students", studentId);
            batch.update(studentRef, {
              examMarks: {
                [selectedSubject]: {
                  [selectedExam]: {
                    mark: mark,
                    obtainedMarks: obtainedMarks,
                    submittedAt: new Date().toISOString(),
                    submittedBy: currentUser.email
                  }
                }
              }
            });
          });
          
          await batch.commit();""",
    new=r"""          // Save marks to localStorage
          marksToSave.forEach(({ studentId, mark, obtainedMarks }) => {
            const studentIndex = students.findIndex(s => s.id === studentId);
            if (studentIndex === -1) return;
            if (!students[studentIndex].examMarks) students[studentIndex].examMarks = {};
            if (!students[studentIndex].examMarks[selectedSubject]) students[studentIndex].examMarks[selectedSubject] = {};
            students[studentIndex].examMarks[selectedSubject][selectedExam] = {
              mark: mark,
              obtainedMarks: obtainedMarks,
              submittedAt: new Date().toISOString(),
              submittedBy: currentUser.email
            };
          });
          lsSaveStudents(students);""",
    label='batch exam marks save'
)

# ──────────────────────────────────────────────────────────────────────────────
# 3. submitIndividualMark – teacher data load
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          try {
            // Get teacher information
            const teacherRef = doc(db, "teachers", currentUser.uid);
            const teacherDoc = await getDoc(teacherRef);
            const teacherData = teacherDoc.exists() ? teacherDoc.data() : {};""",
    new=r"""          try {
            // Get teacher information from localStorage
            const teacherData = lsGetTeacher(currentUser.email) || {};""",
    label='submitIndividualMark teacher load'
)

# ──────────────────────────────────────────────────────────────────────────────
# 4. submitIndividualMark – Firestore updateDoc
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          const studentRef = doc(db, "students", student.id);
          
          // Prepare update data
          const updateData = {
            examMarks: {
              [selectedSubject]: {
                [selectedExam]: {
                  mark: parseFloat(mark),
                  obtainedMarks: parseFloat(obtainedMarks),
                  remarks: remarks,
                  submittedAt: new Date().toISOString(),
                  submittedBy: currentUser.email
                }
              }
            }
          };

          await updateDoc(studentRef, updateData);

          // Update local data
          const studentIndex = students.findIndex(s => s.id === student.id);
          if (studentIndex !== -1) {
            if (!students[studentIndex].examMarks) {
              students[studentIndex].examMarks = {};
            }
            if (!students[studentIndex].examMarks[selectedSubject]) {
              students[studentIndex].examMarks[selectedSubject] = {};
            }
            students[studentIndex].examMarks[selectedSubject][selectedExam] = {
              mark: parseFloat(mark),
              obtainedMarks: parseFloat(obtainedMarks),
              remarks: remarks,
              submittedAt: new Date().toISOString(),
              submittedBy: currentUser.email
            };
          }""",
    new=r"""          // Save to localStorage
          const studentIndex = students.findIndex(s => s.id === student.id);
          if (studentIndex !== -1) {
            if (!students[studentIndex].examMarks) students[studentIndex].examMarks = {};
            if (!students[studentIndex].examMarks[selectedSubject]) students[studentIndex].examMarks[selectedSubject] = {};
            students[studentIndex].examMarks[selectedSubject][selectedExam] = {
              mark: parseFloat(mark),
              obtainedMarks: parseFloat(obtainedMarks),
              remarks: remarks,
              submittedAt: new Date().toISOString(),
              submittedBy: currentUser.email
            };
          }
          lsSaveStudents(students);""",
    label='submitIndividualMark updateDoc'
)

# ──────────────────────────────────────────────────────────────────────────────
# 5. openExamMarksModal – Firestore teacher load
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Get current teacher's information from Firestore
          const teacherRef = doc(db, "teachers", currentUser.uid);
          const teacherDoc = await getDoc(teacherRef);
          
          // Close loading
          Swal.close();
          
          if (!teacherDoc.exists()) {
            Swal.fire({
              icon: 'error',
              title: 'Teacher Profile Not Found',
              text: 'Please complete your teacher profile first by clicking "Update Profile" in the header.',
              confirmButtonColor: '#3085d6',
              confirmButtonText: 'Update Profile'
            }).then((result) => {
              if (result.isConfirmed) {
                openTeacherProfileModal();
              }
            });
            return;
          }
          
          const teacherData = teacherDoc.data();
          console.log("Teacher data retrieved from Firestore:", teacherData);
          
          // Display comprehensive teacher information
          document.getElementById("teacherNameDisplay").textContent = teacherData.name || 'Not Set';
          document.getElementById("teacherEmailDisplay").textContent = currentUser.email;
          document.getElementById("teacherUserId").textContent = currentUser.uid;""",
    new=r"""          // Get current teacher's information from localStorage
          const teacherData = lsGetTeacher(currentUser.email) || { name: 'Teacher', email: currentUser.email, subjects: [] };
          Swal.close();

          // Display comprehensive teacher information
          document.getElementById("teacherNameDisplay").textContent = teacherData.name || 'Not Set';
          document.getElementById("teacherEmailDisplay").textContent = currentUser.email;
          document.getElementById("teacherUserId").textContent = currentUser.email;""",
    label='openExamMarksModal teacher load'
)

# ──────────────────────────────────────────────────────────────────────────────
# 6. updateTeacherProfile – Firestore updateDoc
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Update teacher profile in Firestore
          const teacherRef = doc(db, "teachers", currentUser.uid);
          await updateDoc(teacherRef, {
            name: teacherName,
            subjects: subjectsArray,
            updatedAt: new Date().toISOString()
          });""",
    new=r"""          // Update teacher profile in localStorage
          const existing = lsGetTeacher(currentUser.email) || {};
          const updated = { ...existing, name: teacherName, subjects: subjectsArray, updatedAt: new Date().toISOString() };
          lsSaveTeacher(currentUser.email, updated);
          teacherData = updated;""",
    label='updateTeacherProfile save'
)

# ──────────────────────────────────────────────────────────────────────────────
# 7. openTeacherProfileModal – Firestore getDoc
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Get current teacher's information
          const teacherRef = doc(db, "teachers", currentUser.uid);
          const teacherDoc = await getDoc(teacherRef);
          
          if (teacherDoc.exists()) {
            const teacherData = teacherDoc.data();
            
            // Pre-fill the form with existing data
            document.getElementById("teacherName").value = teacherData.name || '';
            document.getElementById("teacherSubjects").value = teacherData.subjects ? teacherData.subjects.join(', ') : '';
          }""",
    new=r"""          // Get current teacher's information from localStorage
          const td = lsGetTeacher(currentUser.email);
          if (td) {
            document.getElementById("teacherName").value = td.name || '';
            document.getElementById("teacherSubjects").value = td.subjects ? td.subjects.join(', ') : '';
          }""",
    label='openTeacherProfileModal getDoc'
)

# ──────────────────────────────────────────────────────────────────────────────
# 8. refreshTeacherData – entire Firestore block replaced with localStorage
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Get fresh teacher data from Firestore
          const teacherRef = doc(db, "teachers", currentUser.uid);
          const teacherDoc = await getDoc(teacherRef);
          
          if (!teacherDoc.exists()) {
            Swal.fire({
              icon: 'error',
              title: 'Teacher Profile Not Found',
              text: 'Please complete your teacher profile first.',
              confirmButtonColor: '#d33'
            });
            return;
          }
          
          const teacherData = teacherDoc.data();
          console.log("Fresh teacher data from Firestore:", teacherData);
          
          // Update display with fresh data
          document.getElementById("teacherNameDisplay").textContent = teacherData.name || 'Not Set';
          document.getElementById("teacherEmailDisplay").textContent = currentUser.email;
          document.getElementById("teacherUserId").textContent = currentUser.uid;
          
          // Update last updated timestamp
          const lastUpdated = teacherData.updatedAt ? 
            new Date(teacherData.updatedAt).toLocaleString() : 
            'Not available';
          document.getElementById("teacherLastUpdated").textContent = lastUpdated;
          
          // Update subjects display
          const teacherSubjects = teacherData.subjects || [];
          const subjectsDisplay = document.getElementById("teacherSubjectsDisplay");
          if (teacherSubjects.length > 0) {
            subjectsDisplay.innerHTML = teacherSubjects.map(subject => 
              `<span class="badge bg-success me-1 mb-1">${subject}</span>`
            ).join('');
          } else {
            subjectsDisplay.innerHTML = '<span class="badge bg-warning">No subjects assigned</span>';
          }
          
          // Update subject dropdown
          const subjectSelect = document.getElementById("examSubject");
          const currentSubject = subjectSelect.value;
          
          // Rebuild dropdown
          subjectSelect.innerHTML = '<option value="">-- Choose Subject --</option>';
          
          if (teacherSubjects.length > 0) {
            const separatorOption = document.createElement('option');
            separatorOption.disabled = true;
            separatorOption.textContent = '─── Your Teaching Subjects ───';
            subjectSelect.appendChild(separatorOption);
            
            teacherSubjects.forEach(subject => {
              const option = document.createElement('option');
              option.value = subject;
              option.textContent = `📚 ${subject} (Your Subject)`;
              if (subject === currentSubject) option.selected = true;
              subjectSelect.appendChild(option);
            });
            
            const separatorOption2 = document.createElement('option');
            separatorOption2.disabled = true;
            separatorOption2.textContent = '─── Other Subjects ───';""",
    new=r"""          // Get fresh teacher data from localStorage
          const teacherData = lsGetTeacher(currentUser.email) || { name:'Teacher', email:currentUser.email, subjects:[] };
          console.log("Fresh teacher data from localStorage:", teacherData);

          // Update display with fresh data
          document.getElementById("teacherNameDisplay").textContent = teacherData.name || 'Not Set';
          document.getElementById("teacherEmailDisplay").textContent = currentUser.email;
          document.getElementById("teacherUserId").textContent = currentUser.email;

          // Update last updated timestamp
          const lastUpdated = teacherData.updatedAt ? new Date(teacherData.updatedAt).toLocaleString() : 'Not available';
          document.getElementById("teacherLastUpdated").textContent = lastUpdated;

          // Update subjects display
          const teacherSubjects = teacherData.subjects || [];
          const subjectsDisplay = document.getElementById("teacherSubjectsDisplay");
          if (teacherSubjects.length > 0) {
            subjectsDisplay.innerHTML = teacherSubjects.map(subject =>
              `<span class="badge bg-success me-1 mb-1">${subject}</span>`
            ).join('');
          } else {
            subjectsDisplay.innerHTML = '<span class="badge bg-warning">No subjects assigned</span>';
          }

          // Update subject dropdown
          const subjectSelect = document.getElementById("examSubject");
          const currentSubject = subjectSelect.value;
          subjectSelect.innerHTML = '<option value="">-- Choose Subject --</option>';

          if (teacherSubjects.length > 0) {
            const separatorOption = document.createElement('option');
            separatorOption.disabled = true;
            separatorOption.textContent = '─── Your Teaching Subjects ───';
            subjectSelect.appendChild(separatorOption);

            teacherSubjects.forEach(subject => {
              const option = document.createElement('option');
              option.value = subject;
              option.textContent = `📚 ${subject} (Your Subject)`;
              if (subject === currentSubject) option.selected = true;
              subjectSelect.appendChild(option);
            });

            const separatorOption2 = document.createElement('option');
            separatorOption2.disabled = true;
            separatorOption2.textContent = '─── Other Subjects ───';""",
    label='refreshTeacherData Firestore block'
)

# ──────────────────────────────────────────────────────────────────────────────
# 9. refreshTeacherData – Swal success message referencing Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Show success message
          Swal.fire({
            icon: 'success',
            title: 'Data Refreshed!',
            text: 'Teacher data has been successfully refreshed from Firestore.',
            timer: 2000,
            showConfirmButton: false
          });""",
    new=r"""          // Show success message
          Swal.fire({
            icon: 'success',
            title: 'Data Refreshed!',
            text: 'Teacher data has been successfully refreshed.',
            timer: 2000,
            showConfirmButton: false
          });""",
    label='refreshTeacherData success message'
)

# ──────────────────────────────────────────────────────────────────────────────
# 10. refreshTeacherData – error handling referencing Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          console.error("Error refreshing teacher data from Firestore:", error);
          Swal.fire({
            icon: 'error',
            title: 'Refresh Failed',
            text: `Failed to refresh data from Firestore: ${error.message}`,
            confirmButtonColor: '#d33'
          });""",
    new=r"""          console.error("Error refreshing teacher data:", error);
          Swal.fire({
            icon: 'error',
            title: 'Refresh Failed',
            text: `Failed to refresh data: ${error.message}`,
            confirmButtonColor: '#d33'
          });""",
    label='refreshTeacherData error message'
)

# ──────────────────────────────────────────────────────────────────────────────
# 11. refreshDashboardData – Firestore teacher load
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          // Get fresh teacher data from Firestore
          const teacherRef = doc(db, "teachers", currentUser.uid);
          const teacherDoc = await getDoc(teacherRef);
          
          if (!teacherDoc.exists()) {
            Swal.fire({
              icon: 'error',
              title: 'Teacher Profile Not Found',
              text: 'Please complete your teacher profile first.',
              confirmButtonColor: '#d33'
            });
            return;
          }
          
          const teacherData = teacherDoc.data();
          console.log("Fresh teacher data from Firestore:", teacherData);""",
    new=r"""          // Get fresh teacher data from localStorage
          const teacherData = lsGetTeacher(currentUser.email) || { name:'Teacher', email:currentUser.email, subjects:[] };
          console.log("Fresh teacher data:", teacherData);""",
    label='refreshDashboardData teacher load'
)

# ──────────────────────────────────────────────────────────────────────────────
# 12. refreshDashboardData – success message
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          Swal.fire({
            icon: 'success',
            title: 'Dashboard Refreshed!',
            text: `Welcome back, ${teacherData.name}! Dashboard data has been updated from Firestore.`,
            timer: 2000,
            showConfirmButton: false
          });""",
    new=r"""          Swal.fire({
            icon: 'success',
            title: 'Dashboard Refreshed!',
            text: `Welcome back, ${teacherData.name}! Dashboard data has been updated.`,
            timer: 2000,
            showConfirmButton: false
          });""",
    label='refreshDashboardData success'
)

# ──────────────────────────────────────────────────────────────────────────────
# 13. refreshDashboardData – error message
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          console.error("Error refreshing dashboard data from Firestore:", error);
          Swal.fire({
            icon: 'error',
            title: 'Refresh Failed',
            text: `Failed to refresh data from Firestore: ${error.message}`,
            confirmButtonColor: '#d33'
          });""",
    new=r"""          console.error("Error refreshing dashboard data:", error);
          Swal.fire({
            icon: 'error',
            title: 'Refresh Failed',
            text: `Failed to refresh data: ${error.message}`,
            confirmButtonColor: '#d33'
          });""",
    label='refreshDashboardData error'
)

# ──────────────────────────────────────────────────────────────────────────────
# 14. saveQuickMark – Firestore updateDoc
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          const studentRef = doc(db, "students", studentId);
          
          // Prepare update data
          const updateData = {""",
    new=r"""          // Prepare update data (localStorage)
          const updateData = {""",
    label='saveQuickMark studentRef'
)

replace_once(
    old=r"""          await updateDoc(studentRef, updateData);

          // Update local data
          const studentIndex = students.findIndex(s => s.id === studentId);
          if (studentIndex !== -1) {
            if (!students[studentIndex].examMarks) {
              students[studentIndex].examMarks = {};
            }
            if (!students[studentIndex].examMarks[selectedSubject]) {
              students[studentIndex].examMarks[selectedSubject] = {};
            }
            students[studentIndex].examMarks[selectedSubject][selectedExam] = {
              mark: markData.mark,
              obtainedMarks: markData.obtainedMarks,
              submittedAt: new Date().toISOString(),
              submittedBy: currentUser.email
            };
          }""",
    new=r"""          // Save to localStorage
          const studentIndex = students.findIndex(s => s.id === studentId);
          if (studentIndex !== -1) {
            if (!students[studentIndex].examMarks) students[studentIndex].examMarks = {};
            if (!students[studentIndex].examMarks[selectedSubject]) students[studentIndex].examMarks[selectedSubject] = {};
            students[studentIndex].examMarks[selectedSubject][selectedExam] = {
              mark: markData.mark,
              obtainedMarks: markData.obtainedMarks,
              submittedAt: new Date().toISOString(),
              submittedBy: currentUser.email
            };
          }
          lsSaveStudents(students);""",
    label='saveQuickMark updateDoc'
)

# ──────────────────────────────────────────────────────────────────────────────
# 15. openExamMarksModal – loading message referencing Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          Swal.fire({
            title: 'Loading Teacher Data...',
            text: 'Please wait while we retrieve your information from Firestore.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    new=r"""          Swal.fire({
            title: 'Loading Teacher Data...',
            text: 'Please wait while we prepare your dashboard.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    label='openExamMarksModal loading text'
)

# ──────────────────────────────────────────────────────────────────────────────
# 16. openExamMarksModal – success text referencing Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          Swal.fire({
            icon: 'success',
            title: 'Teacher Data Loaded!',
            text: `Welcome back, ${teacherData.name}! Your teaching data has been retrieved from Firestore.`,
            timer: 2000,
            showConfirmButton: false
          });""",
    new=r"""          Swal.fire({
            icon: 'success',
            title: 'Teacher Data Loaded!',
            text: `Welcome back, ${teacherData.name}! Your teaching data is ready.`,
            timer: 2000,
            showConfirmButton: false
          });""",
    label='openExamMarksModal success text'
)

# ──────────────────────────────────────────────────────────────────────────────
# 17. openExamMarksModal – error text referencing Firestore
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          console.error("Error loading teacher data from Firestore:", error);""",
    new=r"""          console.error("Error loading teacher data:", error);""",
    label='openExamMarksModal error log'
)

# ──────────────────────────────────────────────────────────────────────────────
# 18. refreshDashboardData loading text
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          Swal.fire({
            title: 'Refreshing Dashboard...',
            text: 'Please wait while we fetch the latest data from Firestore.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    new=r"""          Swal.fire({
            title: 'Refreshing Dashboard...',
            text: 'Please wait while we refresh the dashboard.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    label='refreshDashboardData loading text'
)

# ──────────────────────────────────────────────────────────────────────────────
# 19. refreshTeacherData loading text
# ──────────────────────────────────────────────────────────────────────────────
replace_once(
    old=r"""          Swal.fire({
            title: 'Refreshing Data...',
            text: 'Please wait while we fetch the latest data from Firestore.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    new=r"""          Swal.fire({
            title: 'Refreshing Data...',
            text: 'Please wait while we refresh your data.',
            allowOutsideClick: false,
            didOpen: () => {
              Swal.showLoading();
            }
          });""",
    label='refreshTeacherData loading text'
)

# ──────────────────────────────────────────────────────────────────────────────
# Save
# ──────────────────────────────────────────────────────────────────────────────
with open(FILE, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'\n=== Done: {changes} replacements applied ===\n')

# Verify no Firestore method calls remain
remaining = [line.strip() for line in content.splitlines()
             if any(t in line for t in ['doc(db,', 'collection(db', 'writeBatch(db', 'getDocs(', 'getDoc(', 'setDoc(', 'deleteDoc(', 'updateDoc(', 'signOut(auth)'])]
if remaining:
    print(f'\nWARNING: {len(remaining)} Firestore calls still remain:')
    for r in remaining[:20]:
        print(f'  -> {r}')
else:
    print('\n[CLEAN] No Firestore method calls remaining!')
