#!/usr/bin/env python3
"""
Smart Stadium Network Topology - Clean Version
Single switch with all hosts on same subnet
"""

from mininet.topo import Topo

class StadiumTopo(Topo):
    def build(self):
        # Single core switch
        core = self.addSwitch('s1')
        
        # 20 hosts (fans) across 4 zones - all on same subnet
        # North zone (5 hosts)
        for i in range(1, 6):
            host = self.addHost(f'n{i}', ip=f'10.0.0.{i}/24')
            self.addLink(host, core)
        
        # South zone (5 hosts)
        for i in range(6, 11):
            host = self.addHost(f's{i}', ip=f'10.0.0.{i}/24')
            self.addLink(host, core)
        
        # East zone (5 hosts)
        for i in range(11, 16):
            host = self.addHost(f'e{i}', ip=f'10.0.0.{i}/24')
            self.addLink(host, core)
        
        # West zone (5 hosts)
        for i in range(16, 21):
            host = self.addHost(f'w{i}', ip=f'10.0.0.{i}/24')
            self.addLink(host, core)
        
        # Servers
        video = self.addHost('video', ip='10.0.0.100/24')
        iot = self.addHost('iot', ip='10.0.0.101/24')
        web = self.addHost('web', ip='10.0.0.102/24')
        
        self.addLink(video, core)
        self.addLink(iot, core)
        self.addLink(web, core)
        
        # Attackers
        attacker1 = self.addHost('attacker1', ip='10.0.0.200/24')
        attacker2 = self.addHost('attacker2', ip='10.0.0.201/24')
        
        self.addLink(attacker1, core)
        self.addLink(attacker2, core)

topos = {'stadium': StadiumTopo}
