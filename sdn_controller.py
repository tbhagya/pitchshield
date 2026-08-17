from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet
from ryu.lib import hub

import time
import numpy as np
import pickle
import os
from collections import defaultdict
import logging

LOG = logging.getLogger(__name__)


class SDNController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(SDNController, self).__init__(*args, **kwargs)

        self.datapaths = {}
        self.mac_to_port = {}

        self.flow_stats = defaultdict(lambda: {
            'packets': 0,
            'bytes': 0,
            'start_time': time.time(),
            'last_time': time.time()
        })

        self.blocked_hosts = {}
        self.block_duration = 60

        self.stats = {
            'packet_rate': 0,
            'blocked_count': 0,
            'attack_count': 0
        }

        self.model = None
        self.scaler = None

        self.load_model()

        self.monitor_thread = hub.spawn(self._monitor_loop)

        LOG.info("SDN Controller Started")

    # -------------------------------------------------
    # Load ML Model
    # -------------------------------------------------

    def load_model(self):
        # Update paths to match your trained model
        model_path = 'ml_models/trained/simple_model.pkl'
        scaler_path = 'ml_models/trained/simple_scaler.pkl'

        try:
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)

                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)

                LOG.info("ML Model Loaded Successfully")
                LOG.info(f"Model type: {type(self.model)}")
                if hasattr(self.model, 'classes_'):
                    LOG.info(f"Model classes: {self.model.classes_}")

            else:
                LOG.warning(f"Model file not found at {model_path}")
                self.model = None

        except Exception as e:
            LOG.error(f"Error loading ML model: {e}")
            self.model = None

    # -------------------------------------------------
    # Switch Connection
    # -------------------------------------------------

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        self.datapaths[datapath.id] = datapath

        parser = datapath.ofproto_parser
        match = parser.OFPMatch()
        actions = [
            parser.OFPActionOutput(datapath.ofproto.OFPP_CONTROLLER)
        ]

        self.add_flow(datapath, 0, match, actions)
        LOG.info(f"Switch {datapath.id} Connected")

    # -------------------------------------------------
    # Add Flow Rule
    # -------------------------------------------------

    def add_flow(self, datapath, priority, match, actions,
                 idle_timeout=0, hard_timeout=0):
        parser = datapath.ofproto_parser

        inst = [
            parser.OFPInstructionActions(
                datapath.ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst,
            idle_timeout=idle_timeout,
            hard_timeout=hard_timeout
        )

        datapath.send_msg(mod)

    # -------------------------------------------------
    # Feature Extraction (5 FEATURES - MATCHING TRAINING)
    # -------------------------------------------------

    def extract_features(self, src_mac):
        stats = self.flow_stats[src_mac]

        duration = time.time() - stats['start_time']
        # Avoid division by zero
        duration = max(duration, 0.001)

        # Calculate features that match your training data
        # Training features: Flow Duration, Total Fwd Packets, Total Backward Packets, Flow Bytes/s, Flow Packets/s
        features = np.array([[
            duration * 1000000,                    # Flow Duration (convert to microseconds)
            stats['packets'],                       # Total Fwd Packets
            0,                                       # Total Backward Packets (estimate - can't measure in this setup)
            stats['bytes'] / duration,               # Flow Bytes/s
            stats['packets'] / duration              # Flow Packets/s
        ]])

        return features

    # -------------------------------------------------
    # Packet In Handler
    # -------------------------------------------------

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        parser = datapath.ofproto_parser

        in_port = msg.match['in_port']

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]

        src = eth.src
        dst = eth.dst

        dpid = datapath.id

        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][src] = in_port

        # Flow installation
        if dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][dst]

            match = parser.OFPMatch(
                in_port=in_port,
                eth_dst=dst
            )

            actions = [
                parser.OFPActionOutput(out_port)
            ]

            self.add_flow(datapath, 1, match, actions, idle_timeout=60)
        else:
            out_port = datapath.ofproto.OFPP_FLOOD

        # Update traffic statistics
        stats = self.flow_stats[src]
        stats['packets'] += 1
        stats['bytes'] += len(msg.data)
        stats['last_time'] = time.time()

        # Check if host is blocked
        if src in self.blocked_hosts:
            if time.time() < self.blocked_hosts[src]:
                return  # Drop packet
            else:
                del self.blocked_hosts[src]
                LOG.info(f"Host Unblocked: {src}")

        # -------------------------------------------------
        # ML ATTACK DETECTION
        # -------------------------------------------------

        if self.model and stats['packets'] > 10 and stats['packets'] % 10 == 0:
            try:
                features = self.extract_features(src)
                features_scaled = self.scaler.transform(features)

                # Get prediction
                prediction = self.model.predict(features_scaled)[0]

                # Check if it's an attack (assuming model returns string labels)
                is_attack = False
                attack_type = "UNKNOWN"

                if isinstance(prediction, str):
                    if prediction != 'BENIGN':
                        is_attack = True
                        attack_type = prediction
                elif isinstance(prediction, (int, np.integer)):
                    # If model returns numeric (0 for benign, 1+ for attacks)
                    if prediction != 0:
                        is_attack = True
                        attack_type = f"ATTACK_TYPE_{prediction}"

                if is_attack:
                    LOG.warning(f"ATTACK DETECTED from {src} (type: {attack_type})")

                    # Block the host
                    self.blocked_hosts[src] = time.time() + self.block_duration
                    self.stats['blocked_count'] += 1
                    self.stats['attack_count'] += 1

                    # Install drop rule for this source
                    match = parser.OFPMatch(eth_src=src)
                    self.add_flow(
                        datapath,
                        100,
                        match,
                        [],  # Empty actions = drop
                        hard_timeout=self.block_duration
                    )

                    return  # Drop current packet

            except Exception as e:
                LOG.error(f"ML Error: {e}")

        # -------------------------------------------------
        # Forward Packet
        # -------------------------------------------------

        actions = [
            parser.OFPActionOutput(out_port)
        ]

        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=msg.data
        )

        datapath.send_msg(out)

    # -------------------------------------------------
    # Monitor Loop
    # -------------------------------------------------

    def _monitor_loop(self):
        while True:
            hub.sleep(10)

            now = time.time()

            # Clean up old flows
            expired = []
            for src, stats in self.flow_stats.items():
                if now - stats['last_time'] > 300:  # 5 minutes timeout
                    expired.append(src)

            for src in expired:
                del self.flow_stats[src]

            LOG.info(
                f"Status: {len(self.flow_stats)} active flows, "
                f"{len(self.blocked_hosts)} hosts blocked, "
                f"Total attacks blocked: {self.stats['blocked_count']}"
            )
