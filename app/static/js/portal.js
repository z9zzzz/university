(() => {
  const toast = (message, kind='success') => {
    const region = document.querySelector('[data-toast-region]');
    if (!region) return;
    const node = document.createElement('div'); node.className = `toast toast-${kind}`; node.textContent = message;
    region.append(node); setTimeout(() => node.remove(), 4200);
  };
  const formData = (form) => {
    const out = {};
    new FormData(form).forEach((value,key) => { out[key] = value; });
    form.querySelectorAll('input[type="checkbox"]').forEach(box => { out[box.name] = box.checked; });
    return out;
  };
  const busy = (form,on) => { const button=form.querySelector('[type="submit"]'); if(button){button.disabled=on;button.dataset.oldText ||= button.textContent;button.textContent=on?'Working…':button.dataset.oldText;} };
  document.addEventListener('submit', async (event) => {
    const form=event.target.closest('[data-api-form],[data-admin-complaint]'); if(!form)return; event.preventDefault();
    const kind=form.dataset.apiForm, values=formData(form); busy(form,true);
    try {
      let result;
      if(form.dataset.adminComplaint){result=await PortalAPI.patch(`/api/admin/complaints/${form.dataset.adminComplaint}`,values);}
      else if(kind==='login'){
        result=await PortalAPI.post('/api/auth/login',values);
        const next=new URLSearchParams(location.search).get('next');
        location.href=(next && next.startsWith('/') && !next.startsWith('//'))?next:(result.role==='admin'?'/admin/':'/student/'); return;
      }
      else if(kind==='register'){
        result=await PortalAPI.post('/api/auth/register',values); location.href='/student/'; return;
      }
      else if(kind==='profile') result=await PortalAPI.patch('/api/student/me',values);
      else if(kind==='complaint') result=await PortalAPI.post('/api/student/complaints',values);
      else if(kind==='change-password'){
        if(values.new_password!==values.confirm_password) throw new Error('The new passwords do not match.');
        delete values.confirm_password; result=await PortalAPI.post('/api/auth/change-password',values); form.reset();
      }
      else if(kind==='course-create') result=await PortalAPI.post('/api/admin/courses',values);
      else if(kind==='course-update') result=await PortalAPI.patch(`/api/admin/courses/${form.dataset.id}`,values);
      else if(kind==='grade-create') result=await PortalAPI.post('/api/admin/grades',values);
      else if(kind==='announcement-create') result=await PortalAPI.post('/api/admin/announcements',values);
      else if(kind==='announcement-update') result=await PortalAPI.patch(`/api/admin/announcements/${form.dataset.id}`,values);
      toast(result?.message || 'Saved successfully.');
      if(['complaint','course-create','course-update','grade-create','announcement-create','announcement-update'].includes(kind) || form.dataset.adminComplaint) setTimeout(()=>location.reload(),650);
    } catch(error) { toast(error.message || 'Something went wrong.','error'); }
    finally { busy(form,false); }
  });
  document.addEventListener('click', async (event) => {
    const target=event.target.closest('[data-enroll],[data-drop-enrollment],[data-delete-course],[data-student-toggle],[data-save-complaint],[data-save-grade],[data-delete-announcement],[data-announcement-toggle],[data-save-contact],[data-logout],[data-theme-toggle],[data-menu-toggle],[data-password-toggle]');
    if(!target)return;
    if(target.matches('[data-theme-toggle]')){document.documentElement.classList.toggle('dark');localStorage.setItem('northstar-theme',document.documentElement.classList.contains('dark')?'dark':'light');return;}
    if(target.matches('[data-menu-toggle]')){document.querySelector('[data-sidebar]')?.classList.toggle('sidebar-open');return;}
    if(target.matches('[data-password-toggle]')){const input=target.parentElement.querySelector('input');input.type=input.type==='password'?'text':'password';target.textContent=input.type==='password'?'Show':'Hide';return;}
    if(target.matches('[data-logout]')){event.preventDefault();try{await PortalAPI.post('/api/auth/logout',{});location.href='/';}catch(e){toast(e.message,'error');}return;}
    const msg=target.dataset.deleteCourse?'Delete this course and its associated enrollment and grade records?':target.dataset.deleteAnnouncement?'Delete this announcement?':target.dataset.dropEnrollment?'Drop this course?':null;
    if(msg&&!confirm(msg))return;
    try {
      if(target.dataset.enroll) await PortalAPI.post('/api/student/enrollments',{course_id:Number(target.dataset.enroll)});
      else if(target.dataset.dropEnrollment) await PortalAPI.delete(`/api/student/enrollments/${target.dataset.dropEnrollment}`);
      else if(target.dataset.deleteCourse) await PortalAPI.delete(`/api/admin/courses/${target.dataset.deleteCourse}`);
      else if(target.dataset.studentToggle){const active=target.dataset.active==='true';await PortalAPI.patch(`/api/admin/students/${target.dataset.studentToggle}`,{is_active:!active});}
      else if(target.dataset.saveComplaint){const id=target.dataset.saveComplaint;await PortalAPI.patch(`/api/admin/complaints/${id}`,{status:document.querySelector(`[data-complaint-status="${id}"]`).value,admin_response:document.querySelector(`[data-complaint-response="${id}"]`).value});}
      else if(target.dataset.saveGrade){const id=target.dataset.saveGrade;await PortalAPI.patch(`/api/admin/grades/${id}`,{grade_value:Number(document.querySelector(`[data-grade-value="${id}"]`).value),comments:document.querySelector(`[data-grade-comments="${id}"]`).value});}
      else if(target.dataset.deleteAnnouncement) await PortalAPI.delete(`/api/admin/announcements/${target.dataset.deleteAnnouncement}`);
      else if(target.dataset.announcementToggle){const published=target.dataset.published==='true';await PortalAPI.patch(`/api/admin/announcements/${target.dataset.announcementToggle}`,{is_published:!published});}
      else if(target.dataset.saveContact){const id=target.dataset.saveContact;await PortalAPI.patch(`/api/admin/contact-messages/${id}`,{status:document.querySelector(`[data-contact-status="${id}"]`).value});}
      else return;
      toast('Changes saved.');setTimeout(()=>location.reload(),500);
    } catch(error){toast(error.message || 'Unable to complete the action.','error');}
  });
  document.querySelector('[data-course-filter]')?.addEventListener('input',(event)=>{
    const q=event.target.value.toLowerCase();let count=0;
    document.querySelectorAll('[data-course-card]').forEach(card=>{const show=card.dataset.search.includes(q);card.hidden=!show;if(show)count++;});
    const empty=document.querySelector('[data-no-courses]');if(empty)empty.hidden=count!==0;
  });
  document.querySelector('[data-admin-filter]')?.addEventListener('input',(event)=>{
    const q=event.target.value.toLowerCase();document.querySelectorAll('[data-row-search]').forEach(row=>row.hidden=!row.dataset.rowSearch.includes(q));
  });
  try{if(localStorage.getItem('northstar-theme')==='dark')document.documentElement.classList.add('dark');}catch{}
})();
