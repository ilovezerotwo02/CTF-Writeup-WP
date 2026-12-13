#!/bin/sh

setup_switch()
{
	local wan_ifname
	wan_ifname=$(uci_get network.wan.ifname) 
	
	ethswctl -c hwstp -i "$wan_ifname" -o enable
}

