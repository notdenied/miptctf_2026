src_dir := $(dir $(lastword $(MAKEFILE_LIST)))

c_src := sc_print.c crackme.c

EXT_CFLAGS ?=

include $(inc_dir)/common.mk

default: log_requested_tgt $(bld_dir)/crackme.elf $(bld_dir)/crackme.hex $(bld_dir)/crackme.dump

log_requested_tgt:
	echo crackme.hex >> $(bld_dir)/test_info

clean:
	$(RM) $(c_objs) $(asm_objs) $(bld_dir)/crackme.elf $(bld_dir)/crackme.hex $(bld_dir)/crackme.dump
