import { Peer } from 'peerjs'

// Só há tráfego externo após host() ou join(). A sinalização usa o PeerJS
// Cloud. O estado viaja em canais WebRTC ordenados entre a mesa e cada pessoa.
const prefix = 'capivara-lunar-v1-'
const idPattern = /^[a-f0-9]{32}$/
const timeout = 20000
const offline = 'Não foi possível conectar à sala. Verifique sua rede e tente de novo.'
const unavailable = 'Sala indisponível. Confira o convite e se o anfitrião está online.'
const lost = 'A conexão com o anfitrião foi encerrada.'
const validRevision = n => Number.isSafeInteger(n) && n >= 0
const validAction = id => typeof id === 'string' && id.length > 0 &&
  id.length <= 128 && !/[\x00-\x1f\x7f]/.test(id)
const validObject = value => value !== null && typeof value === 'object' && !Array.isArray(value)

function randomId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)),
    byte => byte.toString(16).padStart(2, '0')).join('')
}

function readMessage(raw) {
  try {
    const data = JSON.parse(raw)
    if (validObject(data)) return data
  } catch {
    // Ignora pacotes que não pertencem ao protocolo.
  }
  return null
}

// Abrir a página por um segundo convite ou fechar o diálogo pode cancelar
// uma tentativa ainda em andamento com AbortSignal.
function connect(id, { signal, onError, onClose }, setup) {
  return new Promise((resolve, reject) => {
    let peer, retry, timer
    let closed = false
    let active = false

    function finish(message) {
      if (closed) return
      closed = true
      clearTimeout(timer)
      clearTimeout(retry)
      signal?.removeEventListener('abort', close)
      peer?.destroy()
      if (!active) {
        reject(message ? new Error(message) : new DOMException('Conexão cancelada.', 'AbortError'))
      } else if (message) {
        if (onClose) onClose(message)
        else onError?.(message)
      }
    }

    function close() { finish() }
    function ready(session) {
      if (closed || active) return
      active = true
      clearTimeout(timer)
      resolve({ ...session, close })
    }

    if (signal?.aborted) return close()
    signal?.addEventListener('abort', close)
    if (!window.RTCPeerConnection) return finish('Este navegador não tem suporte a WebRTC.')
    timer = setTimeout(() => finish('Tempo de conexão esgotado. Verifique se a rede permite WebRTC.'), timeout)
    try {
      peer = new Peer(id, { secure: true })
      peer.on('call', call => call.close())
      peer.on('error', error => {
        if (closed) return
        if (!active) return finish(error.type === 'peer-unavailable' ? unavailable : offline)
        if (error.type === 'unavailable-id') {
          onError?.('O convite expirou. Para receber novas pessoas, abra outra sala.')
        }
      })
      peer.on('close', () => finish(offline))
      // A perda do servidor de sinalização não derruba os canais já abertos.
      peer.on('disconnected', () => {
        if (closed || !active) return
        clearTimeout(retry)
        retry = setTimeout(() => {
          if (!closed && peer.disconnected && !peer.destroyed) peer.reconnect()
        }, 3000)
      })
      setup({ peer, ready, finish, stopped: () => closed })
    } catch {
      finish(offline)
    }
  })
}

// Envia fatias pequenas para funcionar também com limites baixos de SCTP.
// As fatias seguintes pertencem à mesma mensagem até o marcador final '='.
const partLength = 12000
const maxLength = 256 * 1024
function sendState(channel, raw) {
  let offset = 0
  while (offset < raw.length && channel.open) {
    let end = offset + partLength
    // Evita separar os dois códigos UTF-16 de um emoji na passagem a UTF-8.
    if (raw.charCodeAt(end - 1) >= 0xd800 && raw.charCodeAt(end - 1) <= 0xdbff) end--
    channel.send((end < raw.length ? '+' : '=') + raw.slice(offset, end))
    offset = end
  }
}

export async function host({ capacity, onChange, onAction, onError, signal }) {
  if (!Number.isInteger(capacity) || capacity < 2 || capacity > 4) {
    throw new Error('Escolha de 2 a 4 pessoas.')
  }
  const code = randomId()
  return connect(prefix + code, { onError, signal }, ({ peer, ready, stopped }) => {
    const guests = new Map()
    const tokens = Array(capacity).fill(null)
    let latest = null
    let revision = -1
    function changed() {
      if (!stopped()) onChange?.([0, ...guests.keys()].sort((a, b) => a - b))
    }
    function broadcast(state, next) {
      if (stopped() || !validRevision(next) || next < revision) return false
      const data = new Map()
      for (let i = 1; i < capacity; i++) {
        const view = typeof state === 'function' ? state(i) : state
        if (!validObject(view)) return false
        data.set(i, JSON.stringify({ state: view, revision: next }))
      }
      if ([...data.values()].some(message => message.length > maxLength)) {
        onError?.('A partida ultrapassou o tamanho máximo para sincronização.')
        return false
      }
      revision = next
      latest = { data }
      for (const [i, channel] of guests) sendState(channel, data.get(i))
      return true
    }

    peer.once('open', () => ready({ code, broadcast }))
    peer.on('connection', channel => {
      if (stopped() || channel.serialization !== 'raw') return channel.close()
      let seat = -1
      const deadline = setTimeout(() => channel.close(), timeout)
      channel.on('error', () => channel.close())
      channel.on('close', () => {
        clearTimeout(deadline)
        if (guests.get(seat) !== channel) return
        guests.delete(seat)
        changed()
      })
      channel.on('data', raw => {
        if (stopped() || !channel.open || typeof raw !== 'string' || raw.length > 1024) return
        const message = readMessage(raw)
        if (!message) return

        if (seat < 0) {
          if (message.type !== 'enter') return
          // O identificador de retorno só é entregue pelo canal de dados.
          // Recupera o lugar ao recarregar a aba, enquanto estiver livre.
          const previous = tokens.indexOf(message.token)
          seat = previous > 0 ? previous : tokens.findIndex((_, i) => i > 0 && !guests.has(i))
          if (seat < 0) {
            channel.send('full')
            return
          }
          clearTimeout(deadline)
          const old = guests.get(seat)
          guests.set(seat, channel)
          old?.close()
          tokens[seat] = randomId()
          channel.send(JSON.stringify({ seat, token: tokens[seat] }))
          // onChange pode publicar um estado novo, inclusive iniciar a partida.
          const before = latest
          changed()
          if (before && before === latest) sendState(channel, latest.data.get(seat))
          return
        }

        // O lugar é sempre o do canal. O motor ainda verifica a vez e a ação.
        if (guests.get(seat) !== channel || message.type !== 'action' ||
            !validAction(message.id) || message.revision !== revision || revision < 0) return
        onAction?.(seat, message.id, revision)
      })
    })
  })
}

export async function join(code, { onState, onError, onClose, signal }) {
  if (typeof code !== 'string' || !idPattern.test(code)) throw new Error('Convite inválido.')
  const key = prefix + code
  return connect(prefix + randomId(), { onError, onClose, signal }, ({ peer, ready, finish, stopped }) => {
    peer.on('connection', channel => channel.close())
    peer.once('open', () => {
      if (stopped()) return
      const channel = peer.connect(key, { serialization: 'raw', reliable: true })
      if (!channel) return finish(offline)
      let seat = -1
      let buffer = ''
      let revision = -1

      function send(id, next) {
        if (stopped() || !channel.open || !validAction(id) || next !== revision || revision < 0) return false
        channel.send(JSON.stringify({ type: 'action', id, revision }))
        return true
      }

      channel.on('error', () => finish(lost))
      channel.on('close', () => finish(lost))
      channel.on('open', () => {
        if (stopped()) return
        let token
        try { token = sessionStorage.getItem(key) } catch { /* Armazenamento opcional. */ }
        channel.send(JSON.stringify({ type: 'enter', token }))
      })
      channel.on('data', raw => {
        if (stopped() || typeof raw !== 'string' || raw.length > partLength + 1) return
        if (seat < 0) {
          if (raw === 'full') return finish('A sala está cheia. Peça uma vaga ao anfitrião.')
          const data = readMessage(raw)
          if (!data || !Number.isInteger(data.seat) || data.seat < 1 || data.seat > 3 ||
              !idPattern.test(data.token)) return finish(unavailable)
          seat = data.seat
          try { sessionStorage.setItem(key, data.token) } catch { /* A partida continua sem retomada. */ }
          ready({ seat, send })
          return
        }
        if (raw[0] !== '=' && raw[0] !== '+') return
        buffer += raw.slice(1)
        if (buffer.length > maxLength) return finish('A partida recebida é grande demais.')
        if (raw[0] !== '=') return
        const data = readMessage(buffer)
        buffer = ''
        if (!validObject(data?.state) || !validRevision(data.revision) || data.revision < revision) return
        revision = data.revision
        onState?.(data.state, revision)
      })
    })
  })
}
