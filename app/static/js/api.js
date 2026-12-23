(() => {
  const token = () => document.querySelector('meta[name="csrf-token"]')?.content || '';
  async function request(url, options = {}) {
    const headers = new Headers(options.headers || {});
    headers.set('Accept', 'application/json');
    if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json');
    if (!['GET','HEAD','OPTIONS'].includes((options.method || 'GET').toUpperCase())) headers.set('X-CSRFToken', token());
    let response;
    try { response = await fetch(url, {...options, headers, credentials: 'same-origin'}); }
    catch (e) { throw new Error('Network connection failed. Check that the local server is running.'); }
    let body;
    try { body = await response.json(); } catch { body = {success:false,message:'Unexpected server response',error:'INVALID_RESPONSE'}; }
    if (response.status === 401) { if (!location.pathname.startsWith('/login')) location.href = '/login'; throw new Error(body.message || 'Please sign in again.'); }
    if (response.status === 403) throw new Error(body.message || 'You are not allowed to perform this action.');
    if (!response.ok || body.success === false) throw new Error(body.message || `Request failed (${response.status}).`);
    return body.data;
  }
  window.PortalAPI = {
    request,
    get: (url) => request(url),
    post: (url, body) => request(url,{method:'POST',body:JSON.stringify(body)}),
    patch: (url, body) => request(url,{method:'PATCH',body:JSON.stringify(body)}),
    delete: (url) => request(url,{method:'DELETE'})
  };
})();
