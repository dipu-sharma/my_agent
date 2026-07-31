<template>
  <div class="app-layout">
    <Sidebar :activeTab="activeTab" @update:activeTab="activeTab = $event" />
    <main class="main-content">
      <div class="top-bar">
        <div>
          <h1 class="page-title">Agent Control Dashboard (Nuxt 4)</h1>
          <p style="color: var(--text-muted); font-size: 0.9rem;">
            Real-time multi-channel messaging & auto-reply scheduler
          </p>
        </div>
        <div class="status-badge">
          <span class="pulse-dot"></span>
          System Online & Monitoring
        </div>
      </div>

      <StatsGrid :stats="stats" />

      <MessageInbox
        v-if="activeTab === 'inbox'"
        :messages="messages"
        @filter-channel="handleFilterChannel"
      />

      <ScheduleManager
        v-if="activeTab === 'schedules'"
        :policies="policies"
        @save-policy="handleSavePolicy"
      />

      <OutboundQueue
        v-if="activeTab === 'outbound'"
        :replies="outboundReplies"
      />

      <MessageSimulator
        v-if="activeTab === 'simulator'"
        @simulate="handleSimulate"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import Sidebar from '~/components/Sidebar.vue';
import StatsGrid from '~/components/StatsGrid.vue';
import MessageInbox from '~/components/MessageInbox.vue';
import ScheduleManager from '~/components/ScheduleManager.vue';
import OutboundQueue from '~/components/OutboundQueue.vue';
import MessageSimulator from '~/components/MessageSimulator.vue';

const activeTab = ref('inbox');
const stats = ref({ total_messages: 0, pending_replies: 0, dispatched_replies: 0, active_policies: 4 });
const messages = ref([]);
const outboundReplies = ref([]);
const policies = ref([]);

let timer = null;

const fetchData = async () => {
  try {
    const [statsData, msgsData, outboundData, policiesData] = await Promise.all([
      $fetch('/api/stats').catch(() => stats.value),
      $fetch('/api/messages').catch(() => []),
      $fetch('/api/outbound').catch(() => []),
      $fetch('/api/policies').catch(() => []),
    ]);

    if (statsData) stats.value = statsData;
    if (msgsData) messages.value = msgsData;
    if (outboundData) outboundReplies.value = outboundData;
    if (policiesData) policies.value = policiesData;
  } catch (err) {
    console.error('API Fetch error:', err);
  }
};

const handleFilterChannel = async (channel) => {
  try {
    const url = channel ? `/api/messages?channel=${channel}` : '/api/messages';
    messages.value = await $fetch(url);
  } catch (err) {
    console.error(err);
  }
};

const handleSavePolicy = async (policyData) => {
  try {
    await $fetch('/api/policies', {
      method: 'POST',
      body: policyData
    });
    alert('Policy saved successfully!');
    fetchData();
  } catch (err) {
    console.error(err);
  }
};

const handleSimulate = async (simData) => {
  await $fetch('/api/simulate', {
    method: 'POST',
    body: simData
  });
  setTimeout(fetchData, 500);
};

onMounted(() => {
  fetchData();
  timer = setInterval(fetchData, 3000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>
