<template>
  <div class="glass-panel" style="padding: 24px;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
      <h2 class="section-title">
        <MessageSquare :size="20" color="#6366f1" />
        Multi-Channel Chat History
      </h2>
      <div style="display: flex; gap: 8px;">
        <button
          v-for="ch in channels"
          :key="ch"
          :class="['btn', { 'btn-primary': selectedChannel === ch }]"
          :style="{
            padding: '6px 14px',
            fontSize: '0.8rem',
            background: selectedChannel === ch ? undefined : 'var(--bg-secondary)',
            color: selectedChannel === ch ? '#fff' : 'var(--text-secondary)'
          }"
          @click="handleFilter(ch)"
        >
          {{ ch || 'All Channels' }}
        </button>
      </div>
    </div>

    <div class="table-container">
      <table>
        <thead>
          <tr>
            <th>Channel</th>
            <th>Sender</th>
            <th>Content</th>
            <th>Received At</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="messages.length === 0">
            <td colSpan="5" style="text-align: center; padding: 32px; color: var(--text-muted);">
              No messages ingested yet. Use the Simulator tab to send test messages!
            </td>
          </tr>
          <tr v-for="msg in messages" :key="msg._id || msg.external_id">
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
            <td style="max-width: 340px; word-break: break-word;">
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
import { ref } from 'vue';
import { MessageSquare } from 'lucide-vue-next';

defineProps({
  messages: Array
});

const emit = defineEmits(['filter-channel']);

const selectedChannel = ref('');
const channels = ['', 'WHATSAPP', 'TELEGRAM', 'GMAIL', 'OUTLOOK'];

const handleFilter = (ch) => {
  selectedChannel.value = ch;
  emit('filter-channel', ch);
};
</script>
