const copy = document.querySelector('[data-copy]');
if (copy) {
  const pre = document.querySelector('#citation pre');
  const status = document.querySelector('#citation [role="status"]');
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent);
      status.textContent = 'BibTeX copied.';
    } catch {
      pre.closest('details').open = true;
      const selection = window.getSelection();
      selection.selectAllChildren(pre);
      status.textContent = 'BibTeX selected. Use Copy to save it.';
    }
  });
}
