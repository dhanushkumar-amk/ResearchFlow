const result = document.querySelector('#result');
const sources = document.querySelector('#sources');
const uploadStatus = document.querySelector('#upload-status');
function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}
async function request(url, options) {
  const response = await fetch(url, options);
  if (response.status === 204) return;
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check your input and try again.');
  return data;
}
async function refresh() {
  const docs = await request('/api/documents');
  sources.replaceChildren();
  if (!docs.length) sources.append(element('li', 'No sources added yet.'));
  for (const doc of docs) {
    const row = element('li', '');
    const remove = element('button', 'Remove', 'remove');
    remove.setAttribute('aria-label', 'Remove ' + doc.name);
    remove.onclick = async () => {
      if (!confirm('Remove this document?')) return;
      remove.disabled = true;
      try {
        await request('/api/documents/' + encodeURIComponent(doc.id), { method: 'DELETE' });
        await refresh();
      } catch (error) { uploadStatus.textContent = error.message; }
      finally { remove.disabled = false; }
    };
    row.append(element('span', doc.name + ' · ' + doc.chunks + ' passages'), remove);
    sources.append(row);
  }
}
document.querySelector('#upload').onsubmit = async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('button');
  const data = new FormData();
  data.append('file', document.querySelector('#file').files[0]);
  button.disabled = true;
  uploadStatus.textContent = 'Indexing document…';
  try {
    await request('/api/documents', { method: 'POST', body: data });
    uploadStatus.textContent = 'Document indexed.';
    form.reset();
    await refresh();
  } catch (error) { uploadStatus.textContent = error.message; }
  finally { button.disabled = false; }
};
document.querySelector('#ask').onsubmit = async event => {
  event.preventDefault();
  const button = event.currentTarget.querySelector('button');
  button.disabled = true;
  result.textContent = 'Looking for evidence…';
  try {
    const data = await request('/api/ask', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: document.querySelector('#question').value, strategy: document.querySelector('#strategy').value }),
    });
    result.replaceChildren();
    if (!data.excerpts.length) result.append(element('p', data.answer));
    for (const item of data.excerpts) {
      const c = item.citation;
      result.append(element('blockquote', item.quote), element('div', c.name + (c.page ? ' · page ' + c.page : '') + ' · passage ' + c.ordinal, 'citation'));
    }
    const trace = element('details', '');
    trace.append(element('summary', 'Retrieval trace'), element('p', data.mode));
    const steps = element('ol', '');
    for (const item of data.trace) steps.append(element('li', item.stage + (item.passages === undefined ? '' : ': ' + item.passages + ' passages')));
    trace.append(steps);
    result.append(trace);
  } catch (error) { result.textContent = error.message; }
  finally { button.disabled = false; }
};
refresh().catch(error => { uploadStatus.textContent = error.message; });
