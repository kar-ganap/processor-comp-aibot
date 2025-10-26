import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.applications import ResNet50, MobileNetV2, EfficientNetB0
from tensorflow.keras import layers, models
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input as preprocess_input_mobilenet_v2
from tensorflow.keras.applications.resnet50 import preprocess_input as preprocess_input_resnet
from tensorflow.keras.applications.efficientnet import preprocess_input as preprocess_input_efficientnet

def create_model_for_visualization(img_height, img_width):
    #base_model = ResNet50(weights='imagenet', include_top=False, input_shape=(img_height, img_width, 3))
    base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(img_height, img_width, 3))
    #base_model = EfficientNetB0(weights='imagenet', include_top=False, input_shape=(img_height, img_width, 3))

    for layer in base_model.layers:
        if not isinstance(layer, layers.BatchNormalization):
            layer.trainable = False
        else:
            layer.trainable = True

    x = base_model.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(1024, activation='relu')(x)
    predictions = layers.Dense(1, activation='sigmoid')(x)  # Binary classification layer

    model = models.Model(inputs=base_model.input, outputs=predictions)
    return model

def visualize_model(model_path):
    img_height, img_width = 224, 224
    model = create_model_for_visualization(img_height, img_width)
    #model.load_weights(model_path)

    dummy_input = tf.zeros([1, 224, 224, 3])
    preprocessed_input = preprocess_input_mobilenet_v2(dummy_input)
    #preprocessed_input = preprocess_input_resnet(dummy_input)


    # Set up the TensorBoard writer
    log_dir = 'logs/model_architecture'
    writer = tf.summary.create_file_writer(log_dir)
    # Log the model graph
    tf.summary.trace_on(graph=True, profiler=True)
    # Dummy forward pass to build the model graph
    _ = model(tf.zeros([1, img_height, img_width, 3]))
    model.summary()
    with writer.as_default():
        tf.summary.trace_export(
            name="model_trace",
            step=0,
            profiler_outdir=log_dir
        )

if __name__=="__main__":
    visualize_model('barplot_prediction.hdf5')