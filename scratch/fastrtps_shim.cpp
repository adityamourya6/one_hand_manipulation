#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <dlfcn.h>
#include <iostream>
#include <cstdlib>

extern "C" {
    void* _ZN8eprosima7fastcdr3Cdr9serializeEj(void* this_ptr, unsigned int v) {
        static void* (*orig)(void*, int) = nullptr;
        if (!orig) {
            void* handle = dlopen("libfastcdr.so.2", RTLD_LAZY);
            orig = (void* (*)(void*, int)) dlsym(handle, "_ZN8eprosima7fastcdr3Cdr9serializeEi");
            if (!orig) {
                std::cerr << "Failed to find serializeEi in fastcdr" << std::endl;
                abort();
            }
        }
        return orig(this_ptr, (int)v);
    }

    void* _ZN8eprosima7fastcdr3Cdr9serializeEa(void* this_ptr, signed char v) {
        static void* (*orig)(void*, char) = nullptr;
        if (!orig) {
            void* handle = dlopen("libfastcdr.so.2", RTLD_LAZY);
            orig = (void* (*)(void*, char)) dlsym(handle, "_ZN8eprosima7fastcdr3Cdr9serializeEc");
            if (!orig) {
                std::cerr << "Failed to find serializeEc in fastcdr" << std::endl;
                abort();
            }
        }
        return orig(this_ptr, (char)v);
    }

    void* _ZN8eprosima7fastcdr3Cdr9serializeERKh(void* this_ptr, const unsigned char& v) {
        static void* (*orig)(void*, char) = nullptr;
        if (!orig) {
            void* handle = dlopen("libfastcdr.so.2", RTLD_LAZY);
            orig = (void* (*)(void*, char)) dlsym(handle, "_ZN8eprosima7fastcdr3Cdr9serializeEc");
            if (!orig) {
                std::cerr << "Failed to find serializeEc in fastcdr" << std::endl;
                abort();
            }
        }
        return orig(this_ptr, (char)v);
    }

    void* _ZN8eprosima7fastcdr3Cdr9serializeEPc(void* this_ptr, char* v) {
        static void* (*orig)(void*, const char*) = nullptr;
        if (!orig) {
            void* handle = dlopen("libfastcdr.so.2", RTLD_LAZY);
            orig = (void* (*)(void*, const char*)) dlsym(handle, "_ZN8eprosima7fastcdr3Cdr9serializeEPKc");
            if (!orig) {
                std::cerr << "Failed to find serializeEPKc in fastcdr" << std::endl;
                abort();
            }
        }
        return orig(this_ptr, (const char*)v);
    }
}
