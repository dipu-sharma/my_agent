<template>
  <div class="glass-panel" style="padding: 24px;">
    <!-- Top Filter Header -->
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 16px;">
      <div>
        <h2 class="section-title" style="margin-bottom: 4px;">
          <MessageSquare :size="22" color="#6366f1" />
          Received Messages & Emails
        </h2>
        <p style="color: var(--text-muted); font-size: 0.85rem;">
          View incoming chats from WhatsApp & Telegram alongside emails from Gmail & Outlook.
        </p>
      </div>

      <!-- View Switcher & Channel Filter -->
      <div style="display: flex; gap: 12px; align-items: center;">
        <!-- Category Toggle -->
        <div style="display: flex; background: var(--bg-secondary); padding: 4px; border-radius: 8px; border: 1px solid var(--border-color);">
          <button
            :class="['btn', { 'btn-primary': activeView === 'ALL' }]"
            style="padding: 6px 12px; font-size: 0.8rem; background: activeView === 'ALL' ? undefined : 'transparent'; border: none;"
            @click="activeView = 'ALL'"
          >
            All ({{ messages.length }})
          </button>
          <button
            :class="['btn', { 'btn-primary': activeView === 'CHATS' }]"
            style="padding: 6px 12px; font-size: 0.8rem; background: activeView === 'CHATS' ? undefined : 'transparent'; border: none;"
            @click="activeView = 'CHATS'"
          >
            💬 Instant Chats ({{ chatMessages.length }})
          </button>
          <button
            :class="['btn', { 'btn-primary': activeView === 'EMAILS' }]"
            style="padding: 6px 12px; font-size: 0.8rem; background: activeView === 'EMAILS' ? undefined : 'transparent'; border: none;"
            @click="activeView = 'EMAILS'"
          >
            ✉️ Emails ({{ emailMessages.length }})
          </button>
        </div>

        <!-- Channel Filter -->
        <select
          v-model="selectedChannel"
          style="padding: 8px 14px; font-size: 0.85rem; width: auto;"
          @change="handleFilter(selectedChannel)"
        >
          <option value="">All Channels</option>
          <option value="WHATSAPP">WhatsApp</option>
          <option value="TELEGRAM">Telegram</option>
          <option value="GMAIL">Gmail</option>
          <option value="OUTLOOK">Outlook</option>
        </select>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="filteredMessages.length === 0" style="text-align: center; padding: 48px 24px; color: var(--text-muted);">
      <Inbox :size="48" style="opacity: 0.4; margin-bottom: 12px;" />
      <div style="font-size: 1rem; font-weight: 600; color: var(--text-secondary);">No Messages Found</div>
      <div style="font-size: 0.85rem;">Use the Live Channel Simulator tab to generate test WhatsApp/Telegram messages or Gmail/Outlook emails!</div>
    </div>

    <!-- INSTANT CHATS VIEW (WhatsApp / Telegram) -->
    <div v-else-if="activeView === 'CHATS'" style="display: flex; flex-direction: column; gap: 14px;">
      <div
        v-for="msg in filteredMessages"
        :key="msg._id || msg.external_id"
        class="glass-panel"
        style="padding: 16px 20px; border-left: 4px solid #6366f1; background: rgba(18, 24, 36, 0.9);"
      >
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
          <div style="display: flex; align-items: center; gap: 10px;">
            <div style="width: 36px; height: 36px; border-radius: 50%; background: var(--gradient-brand); display: flex; align-items: center; justify-content: center; font-weight: 700; color: #fff;">
              {{ (msg.sender?.name || 'U').charAt(0).toUpperCase() }}
            </div>
            <div>
              <div style="font-weight: 700; color: var(--text-primary); font-size: 0.95rem;">
                {{ msg.sender?.name || 'Unknown Contact' }}
              </div>
              <div style="font-size: 0.75rem; color: var(--text-muted);">
                {{ msg.sender?.identifier }}
              </div>
            </div>
          </div>

          <div style="display: flex; align-items: center; gap: 10px;">
            <span :class="['channel-pill', msg.channel.toLowerCase()]">
              {{ msg.channel }}
            </span>
            <span style="font-size: 0.75rem; color: var(--text-muted);">
              {{ msg.received_at ? new Date(msg.received_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '' }}
            </span>
          </div>
        </div>

        <!-- Chat Bubble Box -->
        <div style="background: rgba(255, 255, 255, 0.04); padding: 12px 16px; border-radius: 10px; font-size: 0.9rem; color: var(--text-primary); border: 1px solid rgba(255, 255, 255, 0.05);">
          {{ msg.content }}
        </div>

        <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
          <span style="font-size: 0.75rem; color: var(--text-muted);">
            Thread ID: {{ msg.thread_id }}
          </span>
          <span :class="['badge', msg.processed ? 'dispatched' : 'pending']">
            {{ msg.processed ? 'AUTO-REPLY PROCESSED' : 'PENDING EVALUATION' }}
          </span>
        </div>
      </div>
    </div>

    <!-- EMAILS VIEW (Gmail / Outlook) -->
    <div v-else-if="activeView === 'EMAILS'" style="display: flex; flex-direction: column; gap: 14px;">
      <div
        v-for="msg in filteredMessages"
        :key="msg._id || msg.external_id"
        class="glass-panel"
        style="padding: 18px 20px; border-left: 4px solid #ea4335; background: rgba(18, 24, 36, 0.9);"
      >
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <Mail :size="22" color="#ea4335" />
            <div>
              <div style="font-weight: 700; color: var(--text-primary); font-size: 0.95rem;">
                {{ msg.sender?.name || msg.sender?.identifier }}
              </div>
              <div style="font-size: 0.75rem; color: var(--text-muted);">
                From: {{ msg.sender?.identifier }}
              </div>
            </div>
          </div>

          <div style="display: flex; align-items: center; gap: 10px;">
            <span :class="['channel-pill', msg.channel.toLowerCase()]">
              {{ msg.channel }}
            </span>
            <span style="font-size: 0.8rem; color: var(--text-muted);">
              {{ msg.received_at ? new Date(msg.received_at).toLocaleString() : '' }}
            </span>
          </div>
        </div>

        <!-- Email Body Content -->
        <div style="background: rgba(0, 0, 0, 0.2); padding: 14px 18px; border-radius: 8px; font-size: 0.9rem; color: var(--text-secondary); border: 1px solid rgba(255, 255, 255, 0.05); white-space: pre-wrap;">
          {{ msg.content }}
        </div>

        <div style="margin-top: 12px; display: flex; justify-content: space-between; align-items: center;">
          <span style="font-size: 0.75rem; color: var(--text-muted);">
            Message ID: {{ msg.external_id }}
          </span>
          <span :class="['badge', msg.processed ? 'dispatched' : 'pending']">
            {{ msg.processed ? 'EMAIL REPLIED' : 'INGESTED' }}
          </span>
        </div>
      </div>
    </div>

    <!-- ALL COMBINED VIEW TABLE -->
    <div v-else class="table-container">
      <table>
        <thead>
          <tr>
            <th>Type</th>
            <th>Channel</th>
            <th>Sender</th>
            <th>Message / Email Content</th>
            <th>Received At</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="msg in filteredMessages" :key="msg._id || msg.external_id">
            <td>
              <span v-if="['GMAIL', 'OUTLOOK'].includes(msg.channel)" style="color: #ea4335; font-weight: 600; font-size: 0.8rem; display: inline-flex; align-items: center; gap: 4px;">
                <Mail :size="14" /> Email
              </span>
              <span v-else style="color: #25D366; font-weight: 600; font-size: 0.8rem; display: inline-flex; align-items: center; gap: 4px;">
                <MessageSquare :size="14" /> Chat
              </span>
            </td>
            <td>
              <span :class="['channel-pill', msg.channel.toLowerCase()]">
                {{ msg.channel }}
              </span>
            </td>
            <td>
              <div style="font-weight: 600; color: var(--text-primary);">
                {{ msg.sender?.name || 'Unknown' }}
              </div>
              <div style="font-size: 0.75rem; color: var(--text-muted);">
                {{ msg.sender?.identifier }}
              </div>
            </td>
            <td style="max-width: 360px; word-break: break-word;">
              {{ msg.content }}
            </td>
            <td>
              {{ msg.received_at ? new Date(msg.received_at).toLocaleString() : 'Just now' }}
            </td>
            <td>
              <span :class="['badge', msg.processed ? 'dispatched' : 'pending']">
                {{ msg.processed ? 'PROCESSED' : 'INGESTED' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { MessageSquare, Mail, Inbox } from 'lucide-vue-next';

const props = defineProps({
  messages: {
    type: Array,
    default: () => []
  }
});

const emit = defineEmits(['filter-channel']);

const activeView = ref('ALL');
const selectedChannel = ref('');

const chatMessages = computed(() =>
  props.messages.filter(m => ['WHATSAPP', 'TELEGRAM'].includes(m.channel))
);

const emailMessages = computed(() =>
  props.messages.filter(m => ['GMAIL', 'OUTLOOK'].includes(m.channel))
);

const filteredMessages = computed(() => {
  let list = props.messages;
  if (activeView.value === 'CHATS') {
    list = chatMessages.value;
  } else if (activeView.value === 'EMAILS') {
    list = emailMessages.value;
  }

  if (selectedChannel.value) {
    list = list.filter(m => m.channel === selectedChannel.value);
  }
  return list;
});

const handleFilter = (ch) => {
  selectedChannel.value = ch;
  emit('filter-channel', ch);
};
</script>
