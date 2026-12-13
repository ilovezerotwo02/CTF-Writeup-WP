#!/bin/sh /etc/rc.common

START=06

original_kernel_nvram_file="/etc/wlan/kernel_nvram.setting"
original_user_nvram_file="/etc/wlan/user_nvram.setting"
storage_kernel_nvram_file="/tmp/.kernel_nvram.setting"
storage_user_nvram_file="/tmp/.user_nvram.setting"

populate_nvram()
{
    nvram kernelset $1
    return 0
}

start() {
	# initialize kernel nvram
	insmod /lib/modules/*/wlcsm.ko
	cp $original_kernel_nvram_file $storage_kernel_nvram_file

	# load default nvram
	if [ -f $storage_kernel_nvram_file ]; then
		populate_nvram $storage_kernel_nvram_file
		echo "load default nvram success"
	else
		echo "$storage_kernel_nvram_file don't exist! load default nvram failed!"
	fi

	# load flash caldata to system
	echo "start load caldata nvram..."
	cal_cls load

	# initialize user nvram
	cp $original_user_nvram_file $storage_user_nvram_file
}

stop() {
	rmmod wlcsm
}
