// The same form runs on the review page and in the offline ZIP.
(() => {
  const panel = document.getElementById('notes');
  if (!panel) return;
  const records = Array.from(panel.querySelectorAll('fieldset'));
  const status = panel.querySelector('output');
  const app = panel.querySelector('#tested-app');
  const setup = panel.querySelector('#test-setup');
  function progress() {
    const count = records.filter(row => row.querySelector('select').value).length;
    status.textContent = count + ' of ' + records.length + ' recorded';
  }
  panel.addEventListener('change', progress);
  function cell(text) {
    // Treat notes as text even when an editor opens the file in a spreadsheet.
    const plain = /^[\s\u0000-\u001f]*[=+@-]/.test(text) ? "'" + text : text;
    return '"' + plain.replaceAll('"', '""') + '"';
  }
  panel.querySelector('button').addEventListener('click', () => {
    const rows = [['App and version', 'Device, OS and setup', 'Search phrase', 'First result', 'What the app said']];
    for (const row of records) {
      rows.push([app.value, setup.value, row.querySelector('legend').textContent,
        row.querySelector('select').value || 'Not tested', row.querySelector('input').value]);
    }
    const csv = rows.map(row => row.map(cell).join(',')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF', csv, '\r\n'], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'photo-search-notes.csv';
    panel.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });
  panel.hidden = false;
  progress();
})();
