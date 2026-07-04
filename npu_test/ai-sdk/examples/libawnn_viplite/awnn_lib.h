#ifndef __AWNN_LIB_H__
#define __AWNN_LIB_H__
#ifdef __cplusplus
       extern "C" {
#endif

typedef struct Awnn_Context Awnn_Context_t;

// Initialize the NPU runtime — call once per process
void awnn_init();
// Deinitialize the NPU runtime — call on exit or when NPU is no longer needed
void awnn_uninit();
// Load a network from an .nb file and return an Awnn_Context_t handle
Awnn_Context_t *awnn_create(const char *nbg);
// Destroy the network and free all resources associated with the context
void awnn_destroy(Awnn_Context_t *context);
// Copy user input data into the NPU input buffers
void awnn_set_input_buffers(Awnn_Context_t *context, void **input_buffers);
// Return the array of dequantized fp32 output buffers
float **awnn_get_output_buffers(Awnn_Context_t *context);
void *awnn_get_output_buffer(Awnn_Context_t *info, int i);
// Run inference on the loaded network
void awnn_run(Awnn_Context_t *context);
// Dump raw input and output tensors to text files at the given path prefix
void awnn_dump_io(Awnn_Context_t *context, const char *path);

#ifdef __cplusplus
       }
#endif

#endif
