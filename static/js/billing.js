/* ═══════════════════════════════════════════════
   kannan store — Billing JS
   ═══════════════════════════════════════════════ */

let cart    = {};   // { productId: { name, price, stock, unit, qty } }
let pending = null; // temp product while qty modal is open

// ── Filter helpers ─────────────────────────────────────────────────────────

function filterProducts() {
  const q = document.getElementById('productSearch').value.toLowerCase();
  document.querySelectorAll('.product-card').forEach(card => {
    const name = card.dataset.name;
    card.style.display = name.includes(q) ? '' : 'none';
  });
}

function filterCat(btn, cat) {
  document.querySelectorAll('.cat-tab').forEach(t => t.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.product-card').forEach(card => {
    card.style.display = (!cat || card.dataset.cat === cat) ? '' : 'none';
  });
  document.getElementById('productSearch').value = '';
}

// ── Cart ───────────────────────────────────────────────────────────────────

function addToCart(id, name, price, stock, unit) {
  if (stock <= 0) { showToast('Out of stock!', 'danger'); return; }
  const currentQty = cart[id] ? cart[id].qty : 0;
  if (currentQty >= stock) { showToast('Max stock reached!', 'warning'); return; }
  // Show qty modal
  pending = { id, name, price, stock, unit, currentQty };
  document.getElementById('qtyModalTitle').textContent = name;
  document.getElementById('qtyStock').textContent = `${stock} ${unit}`;
  const inp = document.getElementById('qtyInput');
  inp.value = currentQty ? currentQty + 1 : 1;
  inp.max   = stock;
  new bootstrap.Modal(document.getElementById('qtyModal')).show();
  setTimeout(() => inp.select(), 300);
}

function confirmQty() {
  if (!pending) return;
  const qty = parseInt(document.getElementById('qtyInput').value);
  if (!qty || qty < 1) { showToast('Enter valid quantity', 'warning'); return; }
  if (qty > pending.stock) { showToast('Not enough stock!', 'danger'); return; }
  cart[pending.id] = { name: pending.name, price: pending.price, stock: pending.stock, unit: pending.unit, qty };
  bootstrap.Modal.getInstance(document.getElementById('qtyModal')).hide();
  pending = null;
  renderCart();
}

// Allow Enter key in qty modal
document.getElementById('qtyInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') confirmQty();
});

function removeFromCart(id) {
  delete cart[id];
  renderCart();
}

function clearCart() {
  if (Object.keys(cart).length === 0) return;
  if (!confirm('Clear all items from the bill?')) return;
  cart = {};
  renderCart();
}

function renderCart() {
  const ids = Object.keys(cart);
  const empty = document.getElementById('cartEmpty');
  const table = document.getElementById('cartTable');

  if (ids.length === 0) {
    empty.style.display = '';
    table.style.display = 'none';
    return;
  }
  empty.style.display = 'none';
  table.style.display = '';

  let html = '', total = 0;
  ids.forEach(id => {
    const item = cart[id];
    const lineTotal = item.price * item.qty;
    total += lineTotal;
    html += `<tr>
      <td class="fw-500" style="max-width:110px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"
          title="${item.name}">${item.name}</td>
      <td>
        <input type="number" min="1" max="${item.stock}" value="${item.qty}"
               class="form-control form-control-sm text-center" style="width:58px"
               onchange="updateQty(${id}, this.value)"/>
      </td>
      <td>₹${item.price.toFixed(2)}</td>
      <td class="fw-600">₹${lineTotal.toFixed(2)}</td>
      <td>
        <button onclick="removeFromCart(${id})" class="btn-action danger" style="padding:.15rem .45rem">
          <i class="bi bi-x"></i>
        </button>
      </td>
    </tr>`;
  });

  document.getElementById('cartBody').innerHTML = html;
  document.getElementById('subtotal').textContent  = `₹${total.toFixed(2)}`;
  document.getElementById('grandTotal').textContent = `₹${total.toFixed(2)}`;
}

function updateQty(id, val) {
  const qty = parseInt(val);
  if (!qty || qty < 1) { delete cart[id]; renderCart(); return; }
  if (qty > cart[id].stock) {
    showToast(`Only ${cart[id].stock} ${cart[id].unit} available`, 'warning');
    cart[id].qty = cart[id].stock;
  } else {
    cart[id].qty = qty;
  }
  renderCart();
}

// ── Generate Bill ──────────────────────────────────────────────────────────

async function generateBill() {
  const ids = Object.keys(cart);
  if (ids.length === 0) { showToast('Add items to the bill first!', 'warning'); return; }

  const customer  = document.getElementById('customerName').value.trim() || 'Walk-in Customer';
  const items     = ids.map(id => ({
    product_id: parseInt(id),
    name:       cart[id].name,
    qty:        cart[id].qty,
    price:      cart[id].price,
    total:      +(cart[id].price * cart[id].qty).toFixed(2),
  }));
  const grand_total = items.reduce((s, i) => s + i.total, 0);

  const btn = document.querySelector('.btn-generate-bill');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving…';

  try {
    const res  = await fetch('/billing/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ bill_no: BILL_NO, customer, items, grand_total: +grand_total.toFixed(2) }),
    });
    const data = await res.json();
    if (data.success) {
      window.open(`/invoice/${data.bill_id}`, '_blank');
      cart = {};
      renderCart();
      showToast('Bill saved! Invoice opened.', 'success');
      // Reload page for fresh bill number
      setTimeout(() => location.href = '/billing', 1500);
    } else {
      showToast(data.error || 'Error saving bill', 'danger');
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-receipt-cutoff"></i> Generate Bill';
    }
  } catch {
    showToast('Network error. Please try again.', 'danger');
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-receipt-cutoff"></i> Generate Bill';
  }
}

// ── Toast ──────────────────────────────────────────────────────────────────

function showToast(msg, type = 'info') {
  const container = document.querySelector('.flash-container') ||
    (() => {
      const d = document.createElement('div');
      d.className = 'flash-container';
      document.querySelector('.main-content').prepend(d);
      return d;
    })();

  const div = document.createElement('div');
  div.className = `alert alert-${type} alert-dismissible fade show flash-msg`;
  div.innerHTML = `${msg}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
  container.appendChild(div);
  setTimeout(() => bootstrap.Alert.getOrCreateInstance(div).close(), 3500);
}
