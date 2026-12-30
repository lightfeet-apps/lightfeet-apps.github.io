document.querySelector('#guide').onclick = () => document.querySelector('dialog').showModal()
for (const link of document.querySelectorAll('.lang')) {
  link.onclick = () => localStorage.setItem('tj-language', link.dataset.id)
}
