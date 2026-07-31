<template>
  <div class="glass-panel" style="padding: 28px; max-width: 680px; margin: 0 auto;">
    <h2 class="section-title">
      <PlayCircle :size="22" color="#f59e0b" />
      Live Multi-Channel Message Simulator
    </h2>
    <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 24px;">
      Test the multi-channel agent by firing a simulated incoming message from WhatsApp, Telegram, Gmail, or Outlook.
    </p>

    <div v-if="successMsg" style="padding: 12px 16px; border-radius: 8px; background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); margin-bottom: 20px; font-size: 0.9rem;">
      {{ successMsg }}
    </div>

    <form @submit.prevent="handleSubmit">
      <div class="form-group">
        <label>Target Channel</label>
        <select v-model="channel">
          <option value="WHATSAPP">WhatsApp</option>
          <option value="TELEGRAM">Telegram</option>
          <option value="GMAIL">Gmail</option>
          <option value="OUTLOOK">Outlook</option>
        </select>
      </div>

      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
        <div class="form-group">
          <label>Sender Name</label>
          <input type="text" v-model="senderName" required />
        </div>
        <div class="form-group">
          <label>Sender Phone / Email</label>
          <input type="text" v-model="senderIdentifier" required />
        </div>
      </div>

      <div class="form-group">
        <label>Message Content</label>
        <textarea rows="4" v-model="content" required></textarea>
      </div>

      <button type="submit" class="btn btn-primary" :disabled="loading" style="width: 100%;">
        <Send :size="18" /> {{ loading ? 'Simulating Pipeline...' : 'Fire Simulated Webhook Message' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { PlayCircle, Send } from 'lucide-vue-next';

const emit = defineEmits(['simulate']);

const channel = ref('WHATSAPP');
const senderName = ref('John Doe');
const senderIdentifier = ref('+14155552671');
const content = ref('Hi! Can you provide more details about your pricing?');
const loading = ref(false);
const successMsg = ref('');

const handleSubmit = async () => {
  loading.value = true;
  successMsg.value = '';
  try {
    await emit('simulate', {
      channel: channel.value,
      sender_name: senderName.value,
      sender_identifier: senderIdentifier.value,
      content: content.value,
    });
    successMsg.value = `Simulated incoming message on ${channel.value}! Check the Inbox and Outbound Queue.`;
  } catch (err) {
    console.error(err);
  } finally {
    loading.value = false;
  }
};
</script>
