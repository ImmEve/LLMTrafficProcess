from scapy.all import rdpcap, IP, TCP, Raw


class Traffic:
    def __init__(self, pcap, sni_list):
        self.pcap = pcap
        self.sni_list = sni_list
        self.sni_byte_list = [sni.encode('utf-8') for sni in sni_list]
        self.flows = {}
        self.flow2sni = {}
        self.get_llm_flow()
        self.get_packet_seqence()

    def get_llm_flow(self):
        """提取所有符合SNI条件的流，保存在 self.flows 中"""
        packets = rdpcap(self.pcap)

        for packet in packets:
            if IP in packet and TCP in packet:
                ip = packet[IP]
                tcp = packet[TCP]
                src_ip = ip.src
                dst_ip = ip.dst
                src_port = tcp.sport
                dst_port = tcp.dport

                # 构建流的两个方向标识
                flow_forward = (src_ip, dst_ip, src_port, dst_port)
                flow_reverse = (dst_ip, src_ip, dst_port, src_port)

                # 已经识别出的流，直接归入
                if flow_forward in self.flows:
                    self.flows[flow_forward].append(packet)
                elif flow_reverse in self.flows:
                    self.flows[flow_reverse].append(packet)
                else:
                    # 首次识别：仅在 443 下行方向上查 SNI
                    if tcp.dport == 443 and Raw in packet:
                        try:
                            raw_data = bytes(packet[Raw].load)
                            for sni, sni_bytes in zip(self.sni_list, self.sni_byte_list):
                                if sni_bytes in raw_data:
                                    self.flows[flow_forward] = [packet]
                                    self.flow2sni[flow_forward] = sni
                                    break
                        except:
                            pass

    def get_packet_seqence(self):
        """为每条流提取有 payload 的响应包大小序列，保存在 self.response_sequences 中"""
        self.response_sequences = {flow: [] for flow in self.flows.keys()}

        for flow_key, packets in self.flows.items():
            local_ip = flow_key[0]
            for packet in packets:
                if IP in packet and TCP in packet:
                    ip = packet[IP]
                    src_ip = ip.src
                    # 响应方向且带有负载
                    if src_ip != local_ip and Raw in packet:
                        packet_size = len(packet)
                        if 100 < packet_size < 1000:
                            self.response_sequences[flow_key].append(packet_size)
